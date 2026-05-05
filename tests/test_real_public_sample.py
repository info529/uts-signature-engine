from pathlib import Path

from uts_signature.public_city_signature import (
    extract_public_sample_features,
    score_public_sample,
)
from uts_signature.sources.import_workflow import build_import_report
from uts_signature.sources.manifest import load_manifest

ROOT = Path(__file__).resolve().parents[1]
REAL_SAMPLE_PATH = ROOT / "data/public_samples/osm_portland_me_monument_square"
REAL_MANIFEST_PATH = REAL_SAMPLE_PATH / "source_manifest.yaml"
REAL_RAW_FILE = REAL_SAMPLE_PATH / "raw/monument_square_public_osm.geojson"


def test_real_public_sample_manifest_is_valid_and_not_fixture_only() -> None:
    manifest = load_manifest(REAL_MANIFEST_PATH)

    assert manifest.source_id == "osm_portland_me_monument_square"
    assert manifest.source_type == "public_geospatial_export"
    assert manifest.license_or_terms_status == "known"
    assert manifest.include_in_public_repo is True
    assert manifest.public_repo_safe == "yes"
    assert manifest.personal_data_risk == "low"
    assert manifest.source_type != "synthetic_test_fixture"


def test_real_public_sample_has_checksum_coverage() -> None:
    report = build_import_report(REAL_SAMPLE_PATH)

    assert report.manifest_valid is True
    assert report.declared_raw_files == ("raw/monument_square_public_osm.geojson",)
    assert report.present_declared_raw_files == ("raw/monument_square_public_osm.geojson",)
    assert report.raw_file_checksums == {
        "raw/monument_square_public_osm.geojson": (
            "7ea1c5fb0c0795e80480f15db1ebaf4bb85d364b28b18b2c0763211c7482eef0"
        )
    }
    assert not report.checksum_errors
    assert REAL_RAW_FILE.exists()


def test_real_public_sample_feature_extraction_runs_without_network_calls() -> None:
    payload = extract_public_sample_features(REAL_SAMPLE_PATH)
    feature_names = {feature["feature_name"] for feature in payload["extracted_features"]}

    assert payload["not_live_fetched"] is True
    assert payload["source_manifest"]["source_id"] == "osm_portland_me_monument_square"
    assert {
        "building_density",
        "road_intersection_density",
        "transit_stop_density",
        "commercial_poi_density",
        "public_wifi_proxy_density",
        "parking_or_toll_infrastructure_density",
    } <= feature_names


def test_real_public_sample_missing_feature_families_are_data_gaps() -> None:
    payload = extract_public_sample_features(REAL_SAMPLE_PATH)
    feature_names = {feature["feature_name"] for feature in payload["extracted_features"]}
    gaps = {gap["gap"] for gap in payload["data_gaps"]}

    assert "airport_proximity" not in feature_names
    assert any("airport_proximity unavailable" in gap for gap in gaps)
    assert any("not zero exposure" in gap["impact"] for gap in payload["data_gaps"])


def test_real_public_sample_scoring_preserves_provenance() -> None:
    payload = score_public_sample(REAL_SAMPLE_PATH)

    assert payload["data_status"] == "public_sample_file_backed"
    assert payload["fixture_only"] is False
    assert payload["not_for_model_validation"] is True
    assert payload["source_manifest"]["source_id"] == "osm_portland_me_monument_square"
    assert payload["source_manifest"]["raw_file_checksums"]
    assert payload["provenance"]["raw_files"] == ["raw/monument_square_public_osm.geojson"]
    assert payload["provenance"]["source"]["license_or_terms_status"] == "known"
    assert payload["provenance"]["not_live_fetched"] is True
    assert payload["extracted_features"]
    assert payload["vectors"]["travel"]["score"] > 0
    assert payload["vanguard_factor_breakdown"]
    assert payload["data_gaps"]
    assert payload["confidence"] in {"low", "low-medium"}
