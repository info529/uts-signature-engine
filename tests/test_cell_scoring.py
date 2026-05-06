from pathlib import Path

from typer.testing import CliRunner

from uts_signature.cell_scoring import score_public_sample_h3_cells
from uts_signature.cli import app
from uts_signature.spatial_indexing import spatially_index_public_sample
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[1]
MULTI_SOURCE_FIXTURE = (
    ROOT / "tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture"
)
REAL_PUBLIC_SAMPLE = ROOT / "data/public_samples/osm_portland_me_monument_square"


def test_cell_scoring_returns_scored_h3_cells_for_spatial_fixture() -> None:
    result = score_public_sample_h3_cells(MULTI_SOURCE_FIXTURE, h3_resolution=9)

    assert result.scored_cell_count >= 1
    assert result.sample_layout_type == "multi_source"
    assert result.no_coverage_claim is True
    assert all(cell.observation_count > 0 for cell in result.cell_signatures)


def test_each_cell_includes_all_uts_vectors_and_raw_scores() -> None:
    result = score_public_sample_h3_cells(MULTI_SOURCE_FIXTURE, h3_resolution=9)
    first_cell = result.cell_signatures[0]

    assert set(first_cell.vectors) == set(UTS_VECTORS)
    assert set(first_cell.raw_observed_scores) == set(UTS_VECTORS)
    assert set(first_cell.final_scores) == set(UTS_VECTORS)
    for vector in UTS_VECTORS:
        assert "raw_observed_score" in first_cell.vectors[vector]
        assert "final_score" in first_cell.vectors[vector]


def test_final_scores_are_coverage_adjusted() -> None:
    result = score_public_sample_h3_cells(MULTI_SOURCE_FIXTURE, h3_resolution=9)
    first_cell = result.cell_signatures[0]

    for vector in UTS_VECTORS:
        assert first_cell.final_scores[vector] <= first_cell.raw_observed_scores[vector]


def test_selected_h3_cell_scoring_scores_one_cell() -> None:
    spatial = spatially_index_public_sample(MULTI_SOURCE_FIXTURE, h3_resolution=9)
    selected_cell = spatial.cell_summaries[0].h3_cell

    result = score_public_sample_h3_cells(
        MULTI_SOURCE_FIXTURE,
        h3_resolution=9,
        h3_cell=selected_cell,
    )

    assert result.scored_cell_count == 1
    assert result.cell_signatures[0].h3_cell == selected_cell


def test_single_source_cells_are_dampened_and_reported() -> None:
    result = score_public_sample_h3_cells(REAL_PUBLIC_SAMPLE, h3_resolution=9)
    first_cell = result.cell_signatures[0]

    assert first_cell.coverage_summary.single_source_cell is True
    assert first_cell.coverage_summary.dampening_factor < 1
    assert any("single-source" in gap.gap.lower() for gap in first_cell.data_gaps)
    assert first_cell.final_scores["radr_fusion"] <= first_cell.raw_observed_scores[
        "radr_fusion"
    ]


def test_sparse_cells_are_dampened() -> None:
    result = score_public_sample_h3_cells(REAL_PUBLIC_SAMPLE, h3_resolution=12)
    sparse_cells = [
        cell for cell in result.cell_signatures if cell.coverage_summary.sparse_cell
    ]

    assert sparse_cells
    assert all(cell.coverage_summary.dampening_factor < 1 for cell in sparse_cells)
    assert any(
        "sparse" in gap.impact.lower()
        for cell in sparse_cells
        for gap in cell.data_gaps
    )


def test_radr_fusion_is_dampened_without_multi_source_corroboration() -> None:
    result = score_public_sample_h3_cells(REAL_PUBLIC_SAMPLE, h3_resolution=9)
    first_cell = result.cell_signatures[0]

    assert first_cell.source_families_present == ["geospatial_basemap"]
    assert first_cell.vectors["radr_fusion"]["dampening_factor"] < first_cell.vectors[
        "travel"
    ]["dampening_factor"]


def test_non_spatial_observations_do_not_inflate_cell_scores() -> None:
    result = score_public_sample_h3_cells(MULTI_SOURCE_FIXTURE, h3_resolution=9)
    first_cell = result.cell_signatures[0]

    assert first_cell.coverage_summary.non_spatial_context_count == 12
    assert first_cell.coverage_summary.non_spatial_used_for_scoring is False
    assert "gtfs_route_count" not in first_cell.feature_counts


def test_data_gaps_are_present_for_missing_source_and_feature_families() -> None:
    result = score_public_sample_h3_cells(MULTI_SOURCE_FIXTURE, h3_resolution=9)
    first_cell = result.cell_signatures[0]

    assert first_cell.coverage_summary.source_families_missing
    assert first_cell.coverage_summary.feature_families_missing
    assert any("source family is missing" in gap.gap for gap in first_cell.data_gaps)
    assert any("unavailable in H3 cell" in gap.gap for gap in first_cell.data_gaps)


def test_cell_score_cli_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        [
            "public-sample",
            "cell-score",
            "--sample-path",
            str(MULTI_SOURCE_FIXTURE),
            "--h3-resolution",
            "9",
            "--pretty",
        ],
    )

    assert result.exit_code == 0
    assert '"number_of_scored_cells": 2' in result.stdout
    assert '"cell_signatures"' in result.stdout
    assert '"no_coverage_claim": true' in result.stdout
    assert '"radr_fusion"' in result.stdout
