from pathlib import Path

import pytest
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.point_radius import (
    PointRadiusError,
    query_public_sample_point_radius,
    score_public_sample_point_radius,
    validate_point_radius_input,
)
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[1]
MULTI_SOURCE_FIXTURE = (
    ROOT / "tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture"
)


def test_point_radius_query_selects_nearby_observations() -> None:
    result = query_public_sample_point_radius(
        MULTI_SOURCE_FIXTURE,
        query_lat=43.0,
        query_lon=-70.0,
        radius_m=50,
        h3_resolution=9,
    )

    assert result.nearby_observation_count == 5
    assert result.selected_features == {
        "building_density": 1,
        "camera_indicator_density": 1,
        "commercial_poi_density": 1,
        "gtfs_stop_count": 1,
        "traffic_sensor_indicator_density": 1,
    }
    assert result.selected_source_families == [
        "city_open_data",
        "geospatial_basemap",
        "public_transit",
    ]


def test_point_radius_query_excludes_observations_outside_radius() -> None:
    result = query_public_sample_point_radius(
        MULTI_SOURCE_FIXTURE,
        query_lat=43.0,
        query_lon=-70.0,
        radius_m=50,
        h3_resolution=9,
    )

    assert all(observation.distance_m <= 50 for observation in result.nearby_observations)
    assert "rail_station_proximity" not in result.selected_features
    assert "transit_stop_density" not in result.selected_features


def test_invalid_coordinates_fail_clearly() -> None:
    with pytest.raises(PointRadiusError, match="Latitude must be between -90 and 90"):
        validate_point_radius_input(
            query_lat=100,
            query_lon=-70.0,
            radius_m=50,
            h3_resolution=9,
        )


def test_invalid_radius_fails_clearly() -> None:
    with pytest.raises(PointRadiusError, match="Radius must be greater than 0"):
        validate_point_radius_input(
            query_lat=43.0,
            query_lon=-70.0,
            radius_m=0,
            h3_resolution=9,
        )


def test_non_spatial_observations_are_context_not_local_evidence() -> None:
    query = query_public_sample_point_radius(
        MULTI_SOURCE_FIXTURE,
        query_lat=43.0,
        query_lon=-70.0,
        radius_m=50,
        h3_resolution=9,
    )
    scored = score_public_sample_point_radius(
        MULTI_SOURCE_FIXTURE,
        query_lat=43.0,
        query_lon=-70.0,
        radius_m=50,
        h3_resolution=9,
    )

    assert query.non_spatial_observation_count == 12
    assert scored.spatial_coverage_summary["non_spatial_used_for_scoring"] is False
    assert "gtfs_route_count" not in scored.spatial_coverage_summary["selected_features"]


def test_point_radius_scoring_outputs_all_vectors_and_coverage_adjustment() -> None:
    result = score_public_sample_point_radius(
        MULTI_SOURCE_FIXTURE,
        query_lat=43.0,
        query_lon=-70.0,
        radius_m=50,
        h3_resolution=9,
    )

    assert set(result.vectors) == set(UTS_VECTORS)
    assert result.confidence in {"low", "low-medium", "medium", "medium-high", "high"}
    for vector in UTS_VECTORS:
        assert "raw_observed_score" in result.vectors[vector]
        assert "coverage_adjusted_score" in result.vectors[vector]
        assert "final_score" in result.vectors[vector]
        assert result.vectors[vector]["final_score"] <= result.vectors[vector][
            "raw_observed_score"
        ]


def test_missing_source_families_create_data_gaps() -> None:
    result = score_public_sample_point_radius(
        MULTI_SOURCE_FIXTURE,
        query_lat=42.9,
        query_lon=-70.2,
        radius_m=10,
        h3_resolution=9,
    )

    assert result.query_result.nearby_observation_count == 0
    assert any("No coordinate-bearing observations" in gap.gap for gap in result.data_gaps)
    assert any(
        "source family has no coordinate-bearing observations" in gap.gap
        for gap in result.data_gaps
    )


def test_point_radius_cli_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "public-sample",
            "point-radius",
            "--sample-path",
            str(MULTI_SOURCE_FIXTURE),
            "--lat",
            "43.0",
            "--lon",
            "-70.0",
            "--radius-m",
            "50",
            "--h3-resolution",
            "9",
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert '"nearby_observation_count": 5' in result.stdout
    assert '"no_coverage_claim": true' in result.stdout
    assert '"radr_fusion"' in result.stdout
