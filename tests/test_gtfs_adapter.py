from pathlib import Path
from shutil import copy, copytree

import pytest
import yaml
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.public_city_signature import (
    extract_public_sample_features,
    score_public_sample,
)
from uts_signature.sources.checksums import compute_sha256
from uts_signature.sources.gtfs_adapter import (
    GTFSValidationError,
    load_gtfs_feed,
    validate_gtfs_feed,
)
from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[1]
GTFS_FIXTURE_DIR = ROOT / "tests/fixtures/gtfs_minimal"
GTFS_FIXTURE_ZIP = ROOT / "tests/fixtures/gtfs_minimal.zip"
OSM_SAMPLE_PATH = ROOT / "data/public_samples/osm_portland_me_monument_square"


def _write_manifest(sample_path: Path) -> None:
    source_manifest = yaml.safe_load((OSM_SAMPLE_PATH / "source_manifest.yaml").read_text())
    source_manifest.update(
        {
            "source_id": "test_fixture_osm_gtfs_multisource",
            "source_name": "Test fixture OSM and GTFS multi-source sample",
            "source_family": "multi_source_public_sample",
            "source_type": "public_multi_source_sample",
            "retrieval_method": "Test fixture assembly without network access",
            "retrieval_tool": "pytest local fixture copy",
            "retrieval_query_or_area": "Test-only local fixture combining OSM sample and GTFS zip.",
            "geographic_scope": "Small test fixture area; not representative.",
            "transformation_notes": [
                "GTFS input is a synthetic test fixture and is not model evidence."
            ],
            "limitations": [
                "Fixture-only GTFS data is not representative of any transit agency.",
                "Use only for parser and scoring contract tests.",
            ],
            "raw_files": [
                "raw/monument_square_public_osm.geojson",
                "raw/gtfs_minimal.zip",
            ],
            "raw_file_checksums": {
                "raw/monument_square_public_osm.geojson": compute_sha256(
                    sample_path / "raw/monument_square_public_osm.geojson"
                ),
                "raw/gtfs_minimal.zip": compute_sha256(
                    sample_path / "raw/gtfs_minimal.zip"
                ),
            },
            "include_in_public_repo": False,
        }
    )
    (sample_path / "source_manifest.yaml").write_text(
        yaml.safe_dump(source_manifest, sort_keys=False)
    )


def _make_multisource_sample(tmp_path: Path) -> Path:
    sample_path = tmp_path / "sample"
    (sample_path / "raw").mkdir(parents=True)
    (sample_path / "processed").mkdir()
    copy(
        OSM_SAMPLE_PATH / "raw/monument_square_public_osm.geojson",
        sample_path / "raw/monument_square_public_osm.geojson",
    )
    copy(GTFS_FIXTURE_ZIP, sample_path / "raw/gtfs_minimal.zip")
    (sample_path / "README.md").write_text(
        "Test-only multi-source public sample fixture. Not model evidence.\n"
    )
    _write_manifest(sample_path)
    return sample_path


def test_gtfs_adapter_loads_local_directory_without_network_calls() -> None:
    assert "fixture-only" in (GTFS_FIXTURE_DIR / "README.md").read_text()

    summary = load_gtfs_feed(GTFS_FIXTURE_DIR, source_id="test_gtfs_fixture")

    assert summary.source_family == "public_transit"
    assert summary.source_type == "public_static_feed"
    assert summary.stop_count == 3
    assert summary.route_count == 2
    assert summary.trip_count == 3
    assert summary.service_days_present is True
    assert summary.transfer_proxy_count == 2
    assert {feature.feature_name for feature in summary.feature_observations} == {
        "gtfs_stop_count",
        "gtfs_route_count",
        "gtfs_trip_count",
        "gtfs_service_days_present",
        "gtfs_transfer_proxy_count",
        "gtfs_transit_coverage_indicator",
    }


def test_gtfs_adapter_loads_local_zip_without_network_calls() -> None:
    payload = validate_gtfs_feed(GTFS_FIXTURE_ZIP, source_id="test_gtfs_fixture")

    assert payload["valid"] is True
    assert payload["source_family"] == "public_transit"
    assert payload["required_files_present"] == [
        "stops.txt",
        "routes.txt",
        "trips.txt",
        "stop_times.txt",
    ]
    assert payload["not_live_fetched"] is True


def test_gtfs_missing_required_file_has_clear_error(tmp_path: Path) -> None:
    broken = tmp_path / "gtfs_broken"
    copytree(GTFS_FIXTURE_DIR, broken)
    (broken / "stop_times.txt").unlink()

    with pytest.raises(GTFSValidationError, match="stop_times.txt"):
        load_gtfs_feed(broken, source_id="broken")


def test_public_sample_scoring_can_include_osm_and_gtfs(tmp_path: Path) -> None:
    sample_path = _make_multisource_sample(tmp_path)

    payload = score_public_sample(sample_path)
    feature_names = {feature["feature_name"] for feature in payload["extracted_features"]}

    assert payload["source_families_present"] == ["geospatial_basemap", "public_transit"]
    assert payload["source_family_coverage"]["coverage_ratio"] == 0.4
    assert "public_transit" not in payload["source_family_coverage"]["source_families_missing"]
    assert "gtfs_stop_count" in feature_names
    assert "gtfs_trip_count" in feature_names
    assert payload["gtfs_validation"][0]["valid"] is True
    assert payload["vectors"]["travel"]["raw_observed_score"] > 0
    assert payload["vectors"]["travel"]["final_score"] > 0
    assert payload["vectors"]["radr_fusion"]["dampening_factor"] < (
        payload["vectors"]["travel"]["dampening_factor"]
    )
    for vector_score in payload["vectors"].values():
        assert vector_score["vector"] in UTS_VECTORS
        for factor in vector_score["factor_breakdown"]:
            assert factor in VANGUARD_FACTORS


def test_public_sample_extract_features_reports_gtfs_source_family(tmp_path: Path) -> None:
    sample_path = _make_multisource_sample(tmp_path)

    payload = extract_public_sample_features(sample_path)

    assert payload["source_families_present"] == ["geospatial_basemap", "public_transit"]
    assert payload["gtfs_validation"][0]["source_type"] == "public_static_feed"
    assert any(
        feature["feature_name"] == "gtfs_transit_coverage_indicator"
        for feature in payload["extracted_features"]
    )


def test_missing_gtfs_data_remains_data_gap_not_zero_exposure() -> None:
    payload = extract_public_sample_features(OSM_SAMPLE_PATH)

    assert any("GTFS" in gap["gap"] for gap in payload["data_gaps"])
    assert any("not zero exposure" in gap["impact"] for gap in payload["data_gaps"])


def test_validate_gtfs_cli_reports_local_feed_status(tmp_path: Path) -> None:
    sample_path = _make_multisource_sample(tmp_path)
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["sources", "validate-gtfs", "--sample-path", str(sample_path), "--pretty"],
    )

    assert result.exit_code == 0
    assert "public_transit" in result.stdout
    assert "not_live_fetched" in result.stdout
