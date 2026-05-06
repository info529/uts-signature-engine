"""H3 cell-level UTS/VANGUARD scoring for governed public samples."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from uts_signature.confidence import confidence_for_public_sample
from uts_signature.feature_engineering import EXPECTED_PUBLIC_SAMPLE_FEATURES, ExtractedFeature
from uts_signature.h3_grid import H3GridError, is_valid_h3_cell, validate_h3_resolution
from uts_signature.public_city_signature import (
    EXPECTED_PUBLIC_SOURCE_FAMILIES,
    _assess_public_sample_coverage,
    _city_features_from_extracted,
    _coverage_adjusted_vectors,
)
from uts_signature.schemas import (
    CityFeatureSet,
    CoverageAssessment,
    DataGap,
    H3CellCoverageSummary,
    H3CellScoreCollection,
    H3CellScoringRun,
    H3CellSignatureResult,
    H3IndexedFeatureObservation,
)
from uts_signature.scoring import score_city_feature_set
from uts_signature.sources.composition import compose_public_sample, composed_source_provenance
from uts_signature.spatial_indexing import spatially_index_public_sample

CELL_FEATURE_NORMALIZATION_COUNT = 10
SPARSE_CELL_OBSERVATION_THRESHOLD = 3
CELL_SCORING_LIMITATIONS: tuple[str, ...] = (
    "H3 cell scoring uses only coordinate-bearing observations assigned to each H3 cell "
    "from governed local public sample files.",
    "H3 cell scores are local public-source feature summaries only; they are not "
    "surveillance coverage, operational status, feed access, or complete observability.",
    "Single-source and sparse cells are dampened because local public-source evidence is "
    "incomplete.",
    "Missing source families and feature families are data gaps and uncertainty, not low "
    "exposure evidence.",
    "Non-spatial observations are preserved as context only and do not inflate cell scores.",
    "No live fetching, protected scraping, dynamic map UI, Bayesian modeling, factor "
    "graphs, or knowledge graph logic is used.",
)


class H3CellScoringError(ValueError):
    """Raised when H3 cell scoring parameters are invalid."""


def _cell_feature_value(count: int) -> float:
    if count <= 0:
        return 0.0
    return min(1.0, count / CELL_FEATURE_NORMALIZATION_COUNT)


def _cell_extracted_features(
    observations: list[H3IndexedFeatureObservation],
) -> list[ExtractedFeature]:
    features: list[ExtractedFeature] = []
    counts = Counter(observation.feature_name for observation in observations)
    for feature_name, count in sorted(counts.items()):
        provenances = sorted(
            {
                observation.source_provenance
                for observation in observations
                if observation.feature_name == feature_name
            }
        )
        features.append(
            ExtractedFeature(
                feature_name=feature_name,
                value=_cell_feature_value(count),
                units="normalized_count_per_h3_cell",
                source_provenance=",".join(provenances),
                coverage_notes=(
                    f"Derived from {count} coordinate-bearing observation(s) assigned "
                    "to this H3 cell. Non-spatial aggregates are excluded."
                ),
            )
        )
    return features


def _cell_data_gaps(
    *,
    h3_cell: str,
    observation_count: int,
    source_families_present: set[str],
    feature_families_present: set[str],
    non_spatial_count: int,
) -> list[DataGap]:
    gaps: list[DataGap] = []
    if observation_count < SPARSE_CELL_OBSERVATION_THRESHOLD:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="geospatial_context",
                gap=(
                    f"H3 cell {h3_cell} has only {observation_count} coordinate-bearing "
                    "observation(s)."
                ),
                impact=(
                    "Sparse cells are coverage-dampened; missing local observations are "
                    "uncertainty, not low exposure evidence."
                ),
            )
        )
    if len(source_families_present) <= 1:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="source_coverage",
                gap=f"H3 cell {h3_cell} has single-source or no local source-family evidence.",
                impact=(
                    "Single-source cells are dampened and cannot establish strong "
                    "RADR/fusion or high-confidence local exposure."
                ),
            )
        )
    for family in sorted(set(EXPECTED_PUBLIC_SOURCE_FAMILIES) - source_families_present):
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="source_coverage",
                gap=f"{family} source family is missing from H3 cell {h3_cell}.",
                impact=(
                    "Missing source-family evidence is a data gap and source-coverage "
                    "limit, not evidence of low exposure."
                ),
            )
        )
    for feature_name in sorted(set(EXPECTED_PUBLIC_SAMPLE_FEATURES) - feature_families_present):
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="feature_coverage",
                gap=f"{feature_name} unavailable in H3 cell {h3_cell}.",
                impact=(
                    "Unavailable cell-level feature evidence is treated as a data gap, "
                    "not zero exposure."
                ),
            )
        )
    if non_spatial_count:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="geospatial_context",
                gap=(
                    f"{non_spatial_count} non-spatial observation(s) were preserved as "
                    "context outside H3 cell scoring."
                ),
                impact=(
                    "Source-level aggregates and missing-geometry records do not "
                    "inflate local H3 cell scores."
                ),
            )
        )
    return gaps


def _cell_adjusted_coverage(
    coverage: CoverageAssessment,
    *,
    observation_count: int,
    source_family_count: int,
) -> CoverageAssessment:
    sparse_multiplier = 0.65 if observation_count < SPARSE_CELL_OBSERVATION_THRESHOLD else 1.0
    source_multiplier = 0.65 if source_family_count <= 1 else 1.0
    dampening_factor = max(
        0.02,
        min(1.0, coverage.dampening_factor * sparse_multiplier * source_multiplier),
    )
    reasons = [coverage.dampening_reason]
    if source_family_count <= 1:
        reasons.append("Single-source H3 cell dampening applied.")
    if observation_count < SPARSE_CELL_OBSERVATION_THRESHOLD:
        reasons.append("Sparse H3 cell dampening applied.")
    confidence_cap = coverage.coverage_confidence_cap
    if source_family_count <= 1 or observation_count < SPARSE_CELL_OBSERVATION_THRESHOLD:
        confidence_cap = "low"
    return coverage.model_copy(
        update={
            "coverage_ratio": dampening_factor,
            "coverage_confidence_cap": confidence_cap,
            "dampening_factor": dampening_factor,
            "dampening_reason": " ".join(reasons),
        }
    )


def _score_cell(
    *,
    sample_path: Path,
    h3_resolution: int,
    h3_cell: str,
    observations: list[H3IndexedFeatureObservation],
    non_spatial_count: int,
    sample_layout_type: str,
    manifest_valid: bool,
    checksum_valid: bool,
    source_provenance: dict[str, Any],
) -> H3CellSignatureResult:
    observation_count = len(observations)
    feature_counts = dict(sorted(Counter(item.feature_name for item in observations).items()))
    source_families = sorted({item.source_family for item in observations})
    feature_families = sorted(feature_counts)
    extracted = _cell_extracted_features(observations)
    cell_gaps = _cell_data_gaps(
        h3_cell=h3_cell,
        observation_count=observation_count,
        source_families_present=set(source_families),
        feature_families_present=set(feature_families),
        non_spatial_count=non_spatial_count,
    )
    city_feature_set = CityFeatureSet(
        profile_id=f"{sample_path.name}:h3_cell:{h3_cell}",
        display_name=f"H3 cell public sample: {h3_cell}",
        source_type="public_sample_h3_cell_file_backed",
        fixture_only=False,
        not_representative=True,
        provenance=(
            f"{sample_path.name}; h3_resolution={h3_resolution}; h3_cell={h3_cell}; "
            f"source_families={','.join(source_families)}"
        ),
        features=_city_features_from_extracted(extracted),
    )
    signature = score_city_feature_set(
        feature_set=city_feature_set,
        input_profile=f"{sample_path.name}:h3_cell:{h3_cell}",
        data_status="public_sample_h3_cell_file_backed",
        not_for_model_validation=True,
    )
    combined_gaps = [*cell_gaps, *signature.data_gaps]
    coverage, source_coverage, feature_coverage = _assess_public_sample_coverage(
        extracted=extracted,
        feature_gaps=cell_gaps,
        source_families=source_families,
        geographic_scope=f"H3 cell {h3_cell} at resolution {h3_resolution}",
    )
    coverage = _cell_adjusted_coverage(
        coverage,
        observation_count=observation_count,
        source_family_count=len(source_families),
    )
    adjusted_vectors = _coverage_adjusted_vectors(
        signature.vectors,
        coverage=coverage,
        data_gaps=combined_gaps,
    )
    confidence = confidence_for_public_sample(
        base_confidence=signature.confidence,
        manifest_valid=manifest_valid,
        checksum_valid=checksum_valid,
        coverage_confidence_cap=coverage.coverage_confidence_cap,
        feature_coverage_ratio=feature_coverage.coverage_ratio,
        source_coverage_ratio=source_coverage.coverage_ratio,
        data_gap_count=len(combined_gaps),
    )
    raw_scores = {
        vector: float(payload["raw_observed_score"])
        for vector, payload in adjusted_vectors.items()
    }
    final_scores = {
        vector: float(payload["final_score"])
        for vector, payload in adjusted_vectors.items()
    }
    coverage_summary = H3CellCoverageSummary(
        h3_resolution=h3_resolution,
        h3_cell=h3_cell,
        observation_count=observation_count,
        source_families_present=source_families,
        source_families_missing=source_coverage.source_families_missing,
        feature_families_present=feature_families,
        feature_families_missing=feature_coverage.missing_feature_families,
        coverage_ratio=coverage.coverage_ratio,
        dampening_factor=coverage.dampening_factor,
        dampening_reason=coverage.dampening_reason,
        sparse_cell=observation_count < SPARSE_CELL_OBSERVATION_THRESHOLD,
        single_source_cell=len(source_families) <= 1,
        non_spatial_context_count=non_spatial_count,
        non_spatial_used_for_scoring=False,
    )
    provenance_refs = sorted({observation.provenance_ref for observation in observations})
    return H3CellSignatureResult(
        h3_resolution=h3_resolution,
        h3_cell=h3_cell,
        observation_count=observation_count,
        source_families_present=source_families,
        feature_families_present=feature_families,
        feature_counts=feature_counts,
        raw_observed_scores=raw_scores,
        final_scores=final_scores,
        vectors=adjusted_vectors,
        confidence=confidence,
        confidence_assessment={
            "base_confidence": signature.confidence,
            "final_confidence": confidence,
            "coverage_confidence_cap": coverage.coverage_confidence_cap,
            "manifest_valid": manifest_valid,
            "checksum_valid": checksum_valid,
            "reason": (
                "H3 cell confidence is capped by local feature-family coverage, "
                "cell source-family coverage, manifest/checksum status, sparse-cell "
                "status, and data gaps."
            ),
        },
        coverage_summary=coverage_summary,
        coverage_assessment=coverage,
        source_family_coverage=source_coverage,
        feature_family_coverage=feature_coverage,
        vanguard_factor_breakdown={
            vector: vector_payload["factor_breakdown"]
            for vector, vector_payload in adjusted_vectors.items()
        },
        data_gaps=combined_gaps,
        limitations=list(CELL_SCORING_LIMITATIONS),
        provenance_refs=provenance_refs,
        provenance={
            "sample_path": sample_path.as_posix(),
            "layout_type": sample_layout_type,
            "h3_cell": h3_cell,
            "sources": source_provenance,
            "provenance_refs": provenance_refs,
            "non_spatial_used_for_scoring": False,
            "coverage_claim": "none",
            "not_live_fetched": True,
        },
    )


def score_public_sample_h3_cells(
    sample_path: Path,
    *,
    h3_resolution: int = 9,
    h3_cell: str | None = None,
) -> H3CellScoreCollection:
    """Score all H3 cells or one selected cell from a governed public sample."""
    h3_resolution = validate_h3_resolution(h3_resolution)
    if h3_cell is not None and not is_valid_h3_cell(h3_cell):
        raise H3GridError(f"Invalid H3 cell id: {h3_cell}")

    spatial = spatially_index_public_sample(sample_path, h3_resolution=h3_resolution)
    composed = compose_public_sample(sample_path)
    manifest_valid = all(source.import_report.manifest_valid for source in composed.sources)
    checksum_valid = all(not source.import_report.checksum_errors for source in composed.sources)
    source_provenance = composed_source_provenance(composed)
    grouped: dict[str, list[H3IndexedFeatureObservation]] = defaultdict(list)
    for observation in spatial.indexed_observations:
        if observation.h3_cell:
            grouped[observation.h3_cell].append(observation)

    selected_cells = [h3_cell] if h3_cell else sorted(grouped)
    if h3_cell is not None and h3_cell not in grouped:
        raise H3CellScoringError(
            f"H3 cell {h3_cell} has no coordinate-bearing observations in this sample."
        )

    cell_signatures = [
        _score_cell(
            sample_path=sample_path,
            h3_resolution=h3_resolution,
            h3_cell=cell,
            observations=grouped[cell],
            non_spatial_count=len(spatial.non_spatial_observations),
            sample_layout_type=spatial.sample_layout_type,
            manifest_valid=manifest_valid,
            checksum_valid=checksum_valid,
            source_provenance=source_provenance,
        )
        for cell in selected_cells
    ]
    run_metadata = H3CellScoringRun(
        sample_path=sample_path.as_posix(),
        sample_layout_type=spatial.sample_layout_type,
        h3_resolution=h3_resolution,
        requested_h3_cell=h3_cell,
        scored_cell_count=len(cell_signatures),
        indexed_observation_count=len(spatial.indexed_observations),
        non_spatial_context_count=len(spatial.non_spatial_observations),
        source_families_present=spatial.source_families_present,
    )
    return H3CellScoreCollection(
        sample_path=sample_path.as_posix(),
        sample_layout_type=spatial.sample_layout_type,
        h3_resolution=h3_resolution,
        scored_cell_count=len(cell_signatures),
        cell_signatures=cell_signatures,
        run_metadata=run_metadata,
        data_gaps=spatial.data_gaps,
        limitations=list(CELL_SCORING_LIMITATIONS),
        provenance={
            "sample_path": sample_path.as_posix(),
            "layout_type": spatial.sample_layout_type,
            "sources": source_provenance,
            "coverage_claim": "none",
            "not_live_fetched": True,
        },
    )


def h3_cell_score_payload(
    sample_path: Path,
    *,
    h3_resolution: int = 9,
    h3_cell: str | None = None,
) -> dict[str, Any]:
    """Return a CLI-friendly H3 cell scoring payload."""
    result = score_public_sample_h3_cells(
        sample_path,
        h3_resolution=h3_resolution,
        h3_cell=h3_cell,
    )
    payload = result.model_dump()
    payload["number_of_scored_cells"] = result.scored_cell_count
    payload["source_family_coverage_by_cell"] = {
        cell.h3_cell: cell.coverage_summary.source_families_present
        for cell in result.cell_signatures
    }
    payload["feature_family_coverage_by_cell"] = {
        cell.h3_cell: cell.coverage_summary.feature_families_present
        for cell in result.cell_signatures
    }
    return payload
