import json
from pathlib import Path
from shutil import copytree

import pytest
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.h3_grid import H3GridError, is_valid_h3_cell, lat_lon_to_h3_cell
from uts_signature.spatial_indexing import spatially_index_public_sample

ROOT = Path(__file__).resolve().parents[1]
MULTI_SOURCE_FIXTURE = (
    ROOT / "tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture"
)


def test_lat_lon_converts_to_valid_h3_cell() -> None:
    cell = lat_lon_to_h3_cell(43.0, -70.0, 9)

    assert is_valid_h3_cell(cell)


def test_invalid_h3_resolution_fails_clearly() -> None:
    with pytest.raises(H3GridError, match="between 0 and 15"):
        lat_lon_to_h3_cell(43.0, -70.0, 16)


def test_point_feature_observations_are_assigned_to_cells() -> None:
    result = spatially_index_public_sample(MULTI_SOURCE_FIXTURE, h3_resolution=9)

    assert result.run_metadata.indexed_observation_count > 0
    assert result.run_metadata.h3_cell_count > 0
    assert all(observation.h3_cell for observation in result.indexed_observations)
    assert any(
        observation.source_family == "geospatial_basemap"
        for observation in result.indexed_observations
    )
    assert any(
        observation.source_family == "public_transit"
        for observation in result.indexed_observations
    )
    assert any(
        observation.source_family == "city_open_data"
        for observation in result.indexed_observations
    )


def test_polygon_feature_observations_use_centroid_approximation(tmp_path: Path) -> None:
    sample = tmp_path / "sample"
    copytree(MULTI_SOURCE_FIXTURE, sample)
    geojson_path = sample / "sources/osm_overture/raw/sample.geojson"
    payload = json.loads(geojson_path.read_text())
    payload["features"].append(
        {
            "type": "Feature",
            "properties": {"building": "yes"},
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [-70.002, 43.0],
                        [-70.002, 43.002],
                        [-70.0, 43.002],
                        [-70.0, 43.0],
                        [-70.002, 43.0],
                    ]
                ],
            },
        }
    )
    geojson_path.write_text(json.dumps(payload))

    result = spatially_index_public_sample(sample, h3_resolution=9)

    polygon_observations = [
        observation
        for observation in result.indexed_observations
        if observation.geometry_type == "Polygon"
    ]
    assert polygon_observations
    assert all(
        observation.geometry_handling == "centroid_approximation"
        for observation in polygon_observations
    )


def test_features_without_geometry_are_preserved_as_non_spatial(tmp_path: Path) -> None:
    sample = tmp_path / "sample"
    copytree(MULTI_SOURCE_FIXTURE, sample)
    geojson_path = sample / "sources/osm_overture/raw/sample.geojson"
    payload = json.loads(geojson_path.read_text())
    payload["features"].append(
        {
            "type": "Feature",
            "properties": {"building": "yes"},
            "geometry": None,
        }
    )
    geojson_path.write_text(json.dumps(payload))

    result = spatially_index_public_sample(sample, h3_resolution=9)

    assert any(
        observation.geometry_handling == "missing_geometry"
        for observation in result.non_spatial_observations
    )
    assert any("lacked usable coordinates" in gap.gap for gap in result.data_gaps)


def test_cell_summaries_preserve_source_provenance() -> None:
    result = spatially_index_public_sample(MULTI_SOURCE_FIXTURE, h3_resolution=9)

    assert result.cell_summaries
    first = result.cell_summaries[0]
    assert first.feature_names
    assert first.feature_counts
    assert first.source_families_present
    assert first.provenance_refs


def test_spatial_index_cli_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "public-sample",
            "spatial-index",
            "--sample-path",
            str(MULTI_SOURCE_FIXTURE),
            "--h3-resolution",
            "9",
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert '"h3_resolution": 9' in result.stdout
    assert '"cell_summaries"' in result.stdout
    assert '"not_live_fetched": true' in result.stdout
