from pathlib import Path
from shutil import copytree

import pytest
import yaml
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.public_city_signature import (
    extract_public_sample_features,
    score_public_sample,
)
from uts_signature.sources.manifest import ManifestValidationError, load_manifest
from uts_signature.sources.osm_overture_adapter import load_osm_overture_features
from uts_signature.sources.public_sample_loader import load_public_sample
from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PATH = ROOT / "data/public_samples/osm_overture_example"
MANIFEST_PATH = SAMPLE_PATH / "source_manifest.yaml"


def _manifest_payload() -> dict[str, object]:
    return yaml.safe_load(MANIFEST_PATH.read_text())


def test_manifest_validation_passes_for_valid_sample_manifest() -> None:
    manifest = load_manifest(MANIFEST_PATH)

    assert manifest.source_id == "openstreetmap"
    assert manifest.public_repo_safe == "yes"
    assert manifest.source_type == "public_sample_format_fixture"


def test_manifest_validation_fails_when_required_fields_are_missing(tmp_path: Path) -> None:
    payload = _manifest_payload()
    payload.pop("source_id")
    path = tmp_path / "source_manifest.yaml"
    path.write_text(yaml.safe_dump(payload))

    with pytest.raises(ManifestValidationError, match="source_id"):
        load_manifest(path)


def test_manifest_validation_fails_for_synthetic_test_fixture_source_type(
    tmp_path: Path,
) -> None:
    payload = _manifest_payload()
    payload["source_type"] = "synthetic_test_fixture"
    path = tmp_path / "source_manifest.yaml"
    path.write_text(yaml.safe_dump(payload))

    with pytest.raises(ManifestValidationError, match="synthetic_test_fixture"):
        load_manifest(path)


def test_manifest_validation_fails_for_high_personal_data_risk(tmp_path: Path) -> None:
    payload = _manifest_payload()
    payload["personal_data_risk"] = "high"
    path = tmp_path / "source_manifest.yaml"
    path.write_text(yaml.safe_dump(payload))

    with pytest.raises(ManifestValidationError, match="personal_data_risk"):
        load_manifest(path)


def test_public_sample_loader_rejects_missing_manifest(tmp_path: Path) -> None:
    (tmp_path / "raw").mkdir()

    with pytest.raises(ManifestValidationError, match="Missing source manifest"):
        load_public_sample(tmp_path)


def test_public_sample_loader_rejects_raw_files_not_declared(tmp_path: Path) -> None:
    sample = tmp_path / "sample"
    copytree(SAMPLE_PATH, sample)
    (sample / "raw/extra.geojson").write_text('{"type": "FeatureCollection", "features": []}')

    with pytest.raises(ManifestValidationError, match="not declared"):
        load_public_sample(sample)


def test_osm_overture_adapter_loads_local_geojson_without_network_calls() -> None:
    sample = load_public_sample(SAMPLE_PATH)
    features = load_osm_overture_features(sample.raw_files)

    assert features
    assert {feature.source_file for feature in features} == {"sample_osm_pois.geojson"}


def test_feature_extraction_returns_expected_feature_names() -> None:
    payload = extract_public_sample_features(SAMPLE_PATH)
    feature_names = {feature["feature_name"] for feature in payload["extracted_features"]}

    assert {
        "building_density",
        "transit_stop_density",
        "rail_station_proximity",
        "hotel_density",
        "atm_bank_density",
        "commercial_poi_density",
        "public_wifi_proxy_density",
        "camera_indicator_density",
        "traffic_sensor_indicator_density",
        "government_facility_proximity",
        "public_event_venue_density",
        "parking_or_toll_infrastructure_density",
    } <= feature_names


def test_unavailable_features_produce_data_gaps_not_zero_exposure() -> None:
    payload = extract_public_sample_features(SAMPLE_PATH)
    feature_names = {feature["feature_name"] for feature in payload["extracted_features"]}
    gap_text = " ".join(gap["gap"] for gap in payload["data_gaps"])

    assert "airport_proximity" not in feature_names
    assert "airport_proximity unavailable" in gap_text


def test_public_sample_scoring_returns_vectors_factors_and_provenance() -> None:
    payload = score_public_sample(SAMPLE_PATH)

    assert tuple(payload["vectors"]) == UTS_VECTORS
    for vector_score in payload["vectors"].values():
        assert tuple(vector_score["factors"]) == VANGUARD_FACTORS
        assert "raw_observed_score" in vector_score
        assert "coverage_adjusted_score" in vector_score
        assert "final_score" in vector_score
    assert payload["data_status"] == "public_sample_file_backed"
    assert payload["not_live_fetched"] is True
    assert payload["source_manifest"]["source_id"] == "openstreetmap"
    assert payload["provenance"]["raw_files"] == ["raw/sample_osm_pois.geojson"]
    assert payload["coverage_assessment"]["dampening_factor"] < 1.0
    assert payload["data_gaps"]


def test_cli_validate_manifest_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["sources", "validate-manifest", "--path", str(MANIFEST_PATH)],
    )

    assert result.exit_code == 0
    assert "openstreetmap" in result.stdout


def test_cli_public_sample_score_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["public-sample", "score", "--sample-path", str(SAMPLE_PATH)],
    )

    assert result.exit_code == 0
    assert "public_sample_file_backed" in result.stdout
    assert "coverage_assessment" in result.stdout
    assert "raw_observed_score" in result.stdout


def test_synthetic_fixtures_remain_quarantined() -> None:
    assert (ROOT / "data/samples/test_fixtures/city_feature_fixtures.json").exists()
    assert not (ROOT / "data/samples/synthetic_city_features.json").exists()
