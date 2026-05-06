from pathlib import Path
from shutil import copytree

import pytest
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.public_city_signature import (
    extract_public_sample_features,
    score_public_sample,
)
from uts_signature.sources.city_open_data_adapter import (
    CityOpenDataValidationError,
    load_city_open_data_files,
)
from uts_signature.sources.composition import compose_public_sample

ROOT = Path(__file__).resolve().parents[1]
CAMERA_GEOJSON = ROOT / "tests/fixtures/city_open_data/public_camera_metadata.geojson"
TRAFFIC_CSV = ROOT / "tests/fixtures/city_open_data/traffic_sensors.csv"
PHASE08_FIXTURE = ROOT / "tests/fixtures/public_samples/multi_source_osm_gtfs_fixture"
PHASE09_FIXTURE = (
    ROOT / "tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture"
)


def test_city_open_data_adapter_loads_local_geojson_without_network_calls() -> None:
    summary = load_city_open_data_files(
        (CAMERA_GEOJSON,),
        source_id="test_fixture_camera_metadata",
        dataset_type="public_camera_metadata",
    )

    assert summary.not_live_fetched is True
    assert summary.source_family == "city_open_data"
    assert summary.dataset_type == "public_camera_metadata"
    assert summary.record_count == 2
    observation = summary.feature_observations[0]
    assert observation.feature_name == "camera_indicator_density"
    assert "description" in observation.dropped_field_names
    assert "No" not in observation.coverage_notes


def test_city_open_data_adapter_loads_local_csv_without_network_calls() -> None:
    summary = load_city_open_data_files(
        (TRAFFIC_CSV,),
        source_id="test_fixture_traffic_sensors",
        dataset_type="traffic_sensors",
    )

    assert summary.not_live_fetched is True
    assert summary.record_count == 2
    assert summary.feature_observations[0].feature_name == (
        "traffic_sensor_indicator_density"
    )


def test_city_open_data_adapter_rejects_personal_data_like_fields(tmp_path: Path) -> None:
    unsafe = tmp_path / "unsafe.csv"
    unsafe.write_text("id,owner_email,latitude,longitude\n1,person@example.invalid,0,0\n")

    with pytest.raises(CityOpenDataValidationError, match="owner_email"):
        load_city_open_data_files(
            (unsafe,),
            source_id="unsafe_fixture",
            dataset_type="public_facilities",
        )


@pytest.mark.parametrize(
    ("dataset_type", "feature_name"),
    [
        ("public_camera_metadata", "camera_indicator_density"),
        ("traffic_sensors", "traffic_sensor_indicator_density"),
        ("public_wifi_assets", "public_wifi_proxy_density"),
        ("parking_or_toll_assets", "parking_or_toll_infrastructure_density"),
        ("public_facilities", "public_facility_density"),
        ("civic_infrastructure", "civic_infrastructure_indicator_density"),
        ("unknown_public_assets", "civic_infrastructure_indicator_density"),
    ],
)
def test_dataset_type_controls_feature_mapping(
    dataset_type: str,
    feature_name: str,
) -> None:
    summary = load_city_open_data_files(
        (TRAFFIC_CSV,),
        source_id="test_fixture_mapping",
        dataset_type=dataset_type,
    )

    assert summary.feature_observations[0].feature_name == feature_name


def test_city_open_data_features_are_returned_with_provenance() -> None:
    payload = extract_public_sample_features(PHASE09_FIXTURE)
    observations = payload["source_feature_observations"]

    assert payload["source_families_present"] == [
        "city_open_data",
        "geospatial_basemap",
        "public_transit",
    ]
    assert any(
        item["feature_name"] == "camera_indicator_density"
        and item["source_provenance"] == "test_fixture_city_open_data_cameras"
        for item in observations
    )
    assert any(
        item["feature_name"] == "traffic_sensor_indicator_density"
        and item["source_provenance"] == "test_fixture_city_open_data_traffic"
        for item in observations
    )
    assert payload["city_open_data_validation"]


def test_composition_routes_city_open_data_correctly() -> None:
    composed = compose_public_sample(PHASE09_FIXTURE)

    assert "city_open_data" in composed.source_families_present
    assert len(composed.city_open_data_summaries) == 2
    assert {summary.dataset_type for summary in composed.city_open_data_summaries} == {
        "public_camera_metadata",
        "traffic_sensors",
    }


def test_source_family_coverage_improves_with_city_open_data_present() -> None:
    without_city = score_public_sample(PHASE08_FIXTURE)
    with_city = score_public_sample(PHASE09_FIXTURE)

    assert with_city["source_family_coverage"]["coverage_ratio"] > (
        without_city["source_family_coverage"]["coverage_ratio"]
    )
    assert "city_open_data" not in (
        with_city["source_family_coverage"]["source_families_missing"]
    )
    assert "camera_indicator_density" in {
        feature["feature_name"] for feature in with_city["extracted_features"]
    }


def test_missing_city_open_data_becomes_data_gap() -> None:
    payload = extract_public_sample_features(PHASE08_FIXTURE)

    assert "city_open_data" in payload["source_families_missing"]
    assert any("city_open_data" in gap["gap"] for gap in payload["data_gaps"])
    assert any("not as zero exposure" in gap["impact"] for gap in payload["data_gaps"])


def test_validate_city_open_data_cli_reports_local_status() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "sources",
            "validate-city-open-data",
            "--sample-path",
            str(PHASE09_FIXTURE),
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert "city_open_data" in result.stdout
    assert "public_camera_metadata" in result.stdout
    assert "not_live_fetched" in result.stdout


def test_city_open_data_manifest_rejects_personal_fields(tmp_path: Path) -> None:
    sample = tmp_path / "sample"
    copytree(PHASE09_FIXTURE, sample)
    unsafe = sample / "sources/city_open_data_cameras/raw/public_camera_metadata.geojson"
    unsafe.write_text(
        '{"type":"FeatureCollection","features":[{"type":"Feature",'
        '"properties":{"id":"1","contact_phone":"555-0100"},'
        '"geometry":{"type":"Point","coordinates":[0,0]}}]}'
    )

    with pytest.raises(CityOpenDataValidationError, match="contact_phone"):
        compose_public_sample(sample)
