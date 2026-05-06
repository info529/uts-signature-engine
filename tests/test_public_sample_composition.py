from pathlib import Path
from shutil import copytree

import pytest
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.public_city_signature import (
    extract_public_sample_features,
    inspect_public_sample_layout,
    score_public_sample,
)
from uts_signature.sources.composition import compose_public_sample, detect_sample_layout
from uts_signature.sources.manifest import ManifestValidationError

ROOT = Path(__file__).resolve().parents[1]
SINGLE_SOURCE_SAMPLE = ROOT / "data/public_samples/osm_overture_example"
MULTI_SOURCE_FIXTURE = ROOT / "tests/fixtures/public_samples/multi_source_osm_gtfs_fixture"


def test_composition_detects_single_source_layout() -> None:
    assert detect_sample_layout(SINGLE_SOURCE_SAMPLE) == "single_source"

    composed = compose_public_sample(SINGLE_SOURCE_SAMPLE)

    assert composed.layout_type == "single_source"
    assert composed.source_families_present == ("geospatial_basemap",)
    assert "public_transit" in composed.source_families_missing


def test_composition_detects_multi_source_layout_and_validates_manifests() -> None:
    composed = compose_public_sample(MULTI_SOURCE_FIXTURE)

    assert composed.layout_type == "multi_source"
    assert len(composed.sources) == 2
    assert {source.manifest.source_family for source in composed.sources} == {
        "geospatial_basemap",
        "public_transit",
    }
    assert composed.source_families_present == (
        "geospatial_basemap",
        "public_transit",
    )


def test_multi_source_rejects_undeclared_raw_files_per_source(tmp_path: Path) -> None:
    sample = tmp_path / "sample"
    copytree(MULTI_SOURCE_FIXTURE, sample)
    (sample / "sources/osm_overture/raw/undeclared.geojson").write_text(
        '{"type": "FeatureCollection", "features": []}'
    )

    with pytest.raises(ManifestValidationError, match="not declared"):
        compose_public_sample(sample)


def test_composition_calls_right_adapters_and_preserves_provenance() -> None:
    payload = extract_public_sample_features(MULTI_SOURCE_FIXTURE)
    feature_names = {feature["feature_name"] for feature in payload["extracted_features"]}
    observations = payload["source_feature_observations"]

    assert payload["sample_layout_type"] == "multi_source"
    assert payload["source_families_present"] == [
        "geospatial_basemap",
        "public_transit",
    ]
    assert "building_density" in feature_names
    assert "gtfs_stop_count" in feature_names
    assert {item["source_provenance"] for item in observations} >= {
        "test_fixture_osm_overture",
        "test_fixture_gtfs_static",
    }


def test_duplicate_features_emit_aggregation_warning(tmp_path: Path) -> None:
    sample = tmp_path / "sample"
    copytree(MULTI_SOURCE_FIXTURE, sample)
    second = sample / "sources/osm_overture_second"
    copytree(sample / "sources/osm_overture", second)
    manifest_path = second / "source_manifest.yaml"
    manifest_path.write_text(
        manifest_path.read_text().replace(
            "source_id: test_fixture_osm_overture",
            "source_id: test_fixture_osm_overture_second",
        )
    )

    payload = extract_public_sample_features(sample)

    assert any(
        "building_density" in warning
        for warning in payload["aggregation_warnings"]
    )


def test_source_family_coverage_improves_and_radr_stays_dampened() -> None:
    single = score_public_sample(SINGLE_SOURCE_SAMPLE)
    multi = score_public_sample(MULTI_SOURCE_FIXTURE)

    assert multi["source_family_coverage"]["coverage_ratio"] > (
        single["source_family_coverage"]["coverage_ratio"]
    )
    assert multi["vectors"]["radr_fusion"]["dampening_factor"] < (
        multi["vectors"]["travel"]["dampening_factor"]
    )
    assert multi["vectors"]["radr_fusion"]["final_score"] <= (
        multi["vectors"]["radr_fusion"]["raw_observed_score"]
    )


def test_inspect_cli_reports_multi_source_readiness() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "public-sample",
            "inspect",
            "--sample-path",
            str(MULTI_SOURCE_FIXTURE),
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert '"sample_layout_type": "multi_source"' in result.stdout
    assert '"score_ready": true' in result.stdout
    assert "import_reports_by_source" in result.stdout


def test_extract_features_cli_works_for_multi_source_fixture() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "public-sample",
            "extract-features",
            "--sample-path",
            str(MULTI_SOURCE_FIXTURE),
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert "gtfs_stop_count" in result.stdout
    assert "not_live_fetched" in result.stdout


def test_score_cli_works_for_multi_source_fixture() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "public-sample",
            "score",
            "--sample-path",
            str(MULTI_SOURCE_FIXTURE),
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert '"sample_layout_type": "multi_source"' in result.stdout
    assert "source_feature_observations" in result.stdout


def test_inspect_function_reports_license_and_missing_raw_status() -> None:
    payload = inspect_public_sample_layout(MULTI_SOURCE_FIXTURE)

    assert payload["score_ready"] is True
    assert all(not files for files in payload["undeclared_raw_files"].values())
    assert all(not files for files in payload["missing_raw_files"].values())
    assert all(
        status["public_repo_safe"] == "yes"
        for status in payload["license_public_repo_safety_status"].values()
    )
