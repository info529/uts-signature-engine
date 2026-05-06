from pathlib import Path

import pytest
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.route_scoring import (
    RouteScoringError,
    load_route_file,
    score_public_sample_route,
)
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[1]
MULTI_SOURCE_FIXTURE = (
    ROOT / "tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture"
)
REAL_PUBLIC_SAMPLE = ROOT / "data/public_samples/osm_portland_me_monument_square"
ROUTE_FIXTURES = ROOT / "tests/fixtures/routes"


def test_valid_route_file_loads() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_through_observations.json")

    assert route.route_id == "test_route_001"
    assert route.route_name == "Test route through fixture observations"
    assert len(route.points) == 2


def test_invalid_route_coordinates_fail_clearly() -> None:
    with pytest.raises(RouteScoringError, match="Invalid route coordinate"):
        load_route_file(ROUTE_FIXTURES / "invalid_route_coordinate.json")


def test_invalid_buffer_radius_fails_clearly() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_through_observations.json")

    with pytest.raises(RouteScoringError, match="Buffer radius must be greater than 0"):
        score_public_sample_route(
            MULTI_SOURCE_FIXTURE,
            route=route,
            h3_resolution=9,
            buffer_radius_m=0,
        )


def test_route_intersects_expected_h3_cells() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_through_observations.json")
    result = score_public_sample_route(
        MULTI_SOURCE_FIXTURE,
        route=route,
        h3_resolution=9,
        buffer_radius_m=75,
    )

    assert result.traversed_h3_cells == ["892a35592a7ffff", "892a35593d3ffff"]
    assert result.route_cell_coverage.scored_h3_cells == result.traversed_h3_cells


def test_route_finds_nearby_coordinate_bearing_observations() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_through_observations.json")
    result = score_public_sample_route(
        MULTI_SOURCE_FIXTURE,
        route=route,
        h3_resolution=9,
        buffer_radius_m=75,
    )

    assert result.nearby_observation_count == 10
    assert result.source_families_present == [
        "city_open_data",
        "geospatial_basemap",
        "public_transit",
    ]
    assert "camera_indicator_density" in result.feature_families_present


def test_route_missing_observations_is_uncertainty_not_low_exposure_evidence() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_missing_observations.json")
    result = score_public_sample_route(
        MULTI_SOURCE_FIXTURE,
        route=route,
        h3_resolution=9,
        buffer_radius_m=10,
    )

    assert result.nearby_observation_count == 0
    assert all(score == 0.0 for score in result.final_scores.values())
    assert any("No coordinate-bearing observations" in gap.gap for gap in result.data_gaps)
    assert any("uncertainty" in gap.impact for gap in result.data_gaps)


def test_non_spatial_observations_remain_context_only() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_through_observations.json")
    result = score_public_sample_route(
        MULTI_SOURCE_FIXTURE,
        route=route,
        h3_resolution=9,
        buffer_radius_m=75,
    )

    assert result.non_spatial_context_count == 12
    assert result.route_cell_coverage.non_spatial_used_for_scoring is False
    assert "gtfs_route_count" not in result.feature_families_present


def test_route_level_output_includes_all_vectors_and_vanguard_breakdown() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_through_observations.json")
    result = score_public_sample_route(
        MULTI_SOURCE_FIXTURE,
        route=route,
        h3_resolution=9,
        buffer_radius_m=75,
    )

    assert set(result.vectors) == set(UTS_VECTORS)
    assert set(result.vanguard_factor_breakdown) == set(UTS_VECTORS)
    assert result.no_coverage_claim is True


def test_raw_scores_are_preserved_and_final_scores_are_adjusted() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_through_observations.json")
    result = score_public_sample_route(
        MULTI_SOURCE_FIXTURE,
        route=route,
        h3_resolution=9,
        buffer_radius_m=75,
    )

    assert set(result.raw_observed_scores) == set(UTS_VECTORS)
    assert set(result.final_scores) == set(UTS_VECTORS)
    for vector in UTS_VECTORS:
        assert result.final_scores[vector] <= result.raw_observed_scores[vector]
        assert "raw_observed_score" in result.vectors[vector]
        assert "final_score" in result.vectors[vector]


def test_sparse_and_single_source_route_segments_are_reported() -> None:
    sparse_route = load_route_file(ROUTE_FIXTURES / "test_route_missing_observations.json")
    sparse_result = score_public_sample_route(
        MULTI_SOURCE_FIXTURE,
        route=sparse_route,
        h3_resolution=9,
        buffer_radius_m=10,
    )
    single_source_route = load_route_file(
        ROUTE_FIXTURES / "test_route_portland_public_sample.json"
    )
    single_source_result = score_public_sample_route(
        REAL_PUBLIC_SAMPLE,
        route=single_source_route,
        h3_resolution=12,
        buffer_radius_m=20,
    )

    assert any(segment.sparse_segment for segment in sparse_result.segment_exposures)
    assert any(
        segment.single_source_segment
        for segment in single_source_result.segment_exposures
    )


def test_radr_fusion_is_dampened_without_source_family_diversity() -> None:
    route = load_route_file(ROUTE_FIXTURES / "test_route_portland_public_sample.json")
    result = score_public_sample_route(
        REAL_PUBLIC_SAMPLE,
        route=route,
        h3_resolution=9,
        buffer_radius_m=200,
    )

    assert result.source_families_present == ["geospatial_basemap"]
    assert result.vectors["radr_fusion"]["dampening_factor"] < result.vectors[
        "travel"
    ]["dampening_factor"]


def test_route_score_cli_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "public-sample",
            "route-score",
            "--sample-path",
            str(MULTI_SOURCE_FIXTURE),
            "--route-file",
            str(ROUTE_FIXTURES / "test_route_through_observations.json"),
            "--h3-resolution",
            "9",
            "--buffer-radius-m",
            "75",
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert '"route_id": "test_route_001"' in result.stdout
    assert '"nearby_observation_count": 10' in result.stdout
    assert '"no_coverage_claim": true' in result.stdout
    assert '"radr_fusion"' in result.stdout
