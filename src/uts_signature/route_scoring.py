"""Route exposure scoring over file-backed H3 public sample observations."""

from __future__ import annotations

import json
from collections import Counter
from copy import deepcopy
from math import cos, radians
from pathlib import Path
from typing import Any

from uts_signature.cell_scoring import score_public_sample_h3_cells
from uts_signature.h3_grid import lat_lon_to_h3_cell, validate_h3_resolution
from uts_signature.point_radius import haversine_distance_m
from uts_signature.schemas import (
    DataGap,
    H3CellSignatureResult,
    H3IndexedFeatureObservation,
    RouteCellCoverage,
    RouteExposureResult,
    RouteInput,
    RoutePoint,
    RouteScoringRunMetadata,
    RouteSegment,
    RouteSegmentExposure,
)
from uts_signature.sources.composition import compose_public_sample, composed_source_provenance
from uts_signature.spatial_indexing import spatially_index_public_sample
from uts_signature.vectors import UTS_VECTORS

ROUTE_AGGREGATION_RULE = (
    "route_score=max_traversed_cell_score_by_vector; peak H3 cell is preserved for "
    "each vector; missing or unscored route cells reduce confidence through data gaps."
)
ROUTE_SEGMENT_SAMPLE_STEP_M = 25.0
SPARSE_ROUTE_SEGMENT_OBSERVATION_THRESHOLD = 3
ROUTE_LIMITATIONS: tuple[str, ...] = (
    "Route scoring uses only observations already present in governed local public "
    "sample files.",
    "No live routing, geocoding, API fetching, map matching, or protected scraping occurs.",
    "Route geometry is approximated from the supplied coordinate sequence and sampled "
    "along straight segments.",
    "Point-to-segment proximity uses a transparent local equirectangular approximation.",
    "Route scores are public-source feature exposure estimates only; they are not "
    "surveillance coverage, operational status, feed access, or complete observability.",
    "Missing nearby observations, source families, or feature families are uncertainty "
    "and data gaps, not evidence of low exposure.",
    "Non-spatial observations are preserved as context only and do not inflate route "
    "scores.",
    "Dynamic map UI, Bayesian modeling, factor graphs, and knowledge graph logic are "
    "deferred.",
)


class RouteScoringError(ValueError):
    """Raised when route scoring input is invalid."""


def _confidence_rank(label: str) -> int:
    order = {"low": 0, "low-medium": 1, "medium": 2, "medium-high": 3, "high": 4}
    return order.get(label, 0)


def _confidence_from_rank(rank: int) -> str:
    labels = ["low", "low-medium", "medium", "medium-high", "high"]
    return labels[max(0, min(rank, len(labels) - 1))]


def _route_point(payload: dict[str, Any], index: int) -> RoutePoint:
    try:
        return RoutePoint(lat=payload["lat"], lon=payload["lon"])
    except KeyError as exc:
        raise RouteScoringError(f"Route point {index} must include lat and lon.") from exc
    except ValueError as exc:
        raise RouteScoringError(f"Invalid route coordinate at point {index}: {exc}") from exc


def load_route_file(route_file: Path) -> RouteInput:
    """Load the documented JSON route fixture format."""
    try:
        payload = json.loads(route_file.read_text())
    except json.JSONDecodeError as exc:
        raise RouteScoringError(f"Invalid route JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise RouteScoringError("Route file must contain a JSON object.")
    route_id = str(payload.get("route_id") or route_file.stem)
    route_name = payload.get("route_name")
    points_payload = payload.get("points")
    if not isinstance(points_payload, list) or len(points_payload) < 2:
        raise RouteScoringError("Route must include at least two ordered points.")
    points = [
        _route_point(dict(point), index)
        for index, point in enumerate(points_payload)
    ]
    return RouteInput(route_id=route_id, route_name=route_name, points=points)


def validate_route_input(
    route: RouteInput,
    *,
    h3_resolution: int,
    buffer_radius_m: float,
) -> RouteInput:
    """Validate route scoring parameters."""
    validate_h3_resolution(h3_resolution)
    try:
        buffer_radius_m = float(buffer_radius_m)
    except (TypeError, ValueError) as exc:
        raise RouteScoringError("Buffer radius must be numeric.") from exc
    if buffer_radius_m <= 0:
        raise RouteScoringError(
            f"Buffer radius must be greater than 0 meters; got {buffer_radius_m}."
        )
    if len(route.points) < 2:
        raise RouteScoringError("Route must include at least two ordered points.")
    return route


def _interpolate_points(start: RoutePoint, end: RoutePoint) -> list[RoutePoint]:
    distance_m = haversine_distance_m(start.lat, start.lon, end.lat, end.lon)
    steps = max(1, int(distance_m // ROUTE_SEGMENT_SAMPLE_STEP_M))
    return [
        RoutePoint(
            lat=start.lat + (end.lat - start.lat) * index / steps,
            lon=start.lon + (end.lon - start.lon) * index / steps,
        )
        for index in range(steps + 1)
    ]


def _route_segments(route: RouteInput, h3_resolution: int) -> list[RouteSegment]:
    segments: list[RouteSegment] = []
    for index, (start, end) in enumerate(zip(route.points, route.points[1:], strict=False)):
        sampled = _interpolate_points(start, end)
        traversed_cells = sorted(
            {
                lat_lon_to_h3_cell(point.lat, point.lon, h3_resolution)
                for point in sampled
            }
        )
        segments.append(
            RouteSegment(
                segment_index=index,
                start=start,
                end=end,
                distance_m=haversine_distance_m(start.lat, start.lon, end.lat, end.lon),
                sampled_points=sampled,
                traversed_h3_cells=traversed_cells,
            )
        )
    return segments


def _segment_distance_m(
    point: RoutePoint,
    start: RoutePoint,
    end: RoutePoint,
) -> float:
    """Approximate point-to-segment distance with a local equirectangular projection."""
    ref_lat = radians((start.lat + end.lat + point.lat) / 3)
    meters_per_degree_lat = 111_320.0
    meters_per_degree_lon = 111_320.0 * cos(ref_lat)

    def xy(route_point: RoutePoint) -> tuple[float, float]:
        return (
            route_point.lon * meters_per_degree_lon,
            route_point.lat * meters_per_degree_lat,
        )

    px, py = xy(point)
    ax, ay = xy(start)
    bx, by = xy(end)
    dx = bx - ax
    dy = by - ay
    if dx == 0 and dy == 0:
        return haversine_distance_m(point.lat, point.lon, start.lat, start.lon)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    nearest = RoutePoint(
        lat=(ay + t * dy) / meters_per_degree_lat,
        lon=(ax + t * dx) / meters_per_degree_lon,
    )
    return haversine_distance_m(point.lat, point.lon, nearest.lat, nearest.lon)


def _near_route_observations(
    indexed_observations: list[H3IndexedFeatureObservation],
    segments: list[RouteSegment],
    buffer_radius_m: float,
) -> tuple[list[H3IndexedFeatureObservation], dict[int, list[H3IndexedFeatureObservation]]]:
    route_nearby: dict[str, H3IndexedFeatureObservation] = {}
    by_segment: dict[int, list[H3IndexedFeatureObservation]] = {}
    for segment in segments:
        segment_nearby: dict[str, H3IndexedFeatureObservation] = {}
        for observation in indexed_observations:
            if observation.latitude is None or observation.longitude is None:
                continue
            point = RoutePoint(lat=observation.latitude, lon=observation.longitude)
            distance_m = _segment_distance_m(point, segment.start, segment.end)
            if distance_m <= buffer_radius_m:
                segment_nearby[observation.provenance_ref + observation.feature_name] = observation
                route_nearby[observation.provenance_ref + observation.feature_name] = observation
        by_segment[segment.segment_index] = list(segment_nearby.values())
    return list(route_nearby.values()), by_segment


def _zero_scores() -> dict[str, float]:
    return {vector: 0.0 for vector in UTS_VECTORS}


def _aggregate_cell_scores(
    cells: list[H3CellSignatureResult],
) -> tuple[dict[str, Any], dict[str, float], dict[str, float], dict[str, str | None]]:
    raw_scores = _zero_scores()
    final_scores = _zero_scores()
    peak_cells: dict[str, str | None] = {vector: None for vector in UTS_VECTORS}
    vectors: dict[str, Any] = {}
    for vector in UTS_VECTORS:
        if not cells:
            vectors[vector] = {
                "vector": vector,
                "score": 0.0,
                "raw_observed_score": 0.0,
                "coverage_adjusted_score": 0.0,
                "final_score": 0.0,
                "factor_breakdown": {},
                "aggregation_rule": ROUTE_AGGREGATION_RULE,
                "peak_h3_cell": None,
            }
            continue
        peak_cell = max(cells, key=lambda cell: cell.final_scores[vector])
        raw_scores[vector] = peak_cell.raw_observed_scores[vector]
        final_scores[vector] = peak_cell.final_scores[vector]
        peak_cells[vector] = peak_cell.h3_cell
        payload = deepcopy(peak_cell.vectors[vector])
        payload["score"] = final_scores[vector]
        payload["raw_observed_score"] = raw_scores[vector]
        payload["coverage_adjusted_score"] = final_scores[vector]
        payload["final_score"] = final_scores[vector]
        payload["aggregation_rule"] = ROUTE_AGGREGATION_RULE
        payload["peak_h3_cell"] = peak_cell.h3_cell
        vectors[vector] = payload
    return vectors, raw_scores, final_scores, peak_cells


def _route_data_gaps(
    *,
    traversed_cells: set[str],
    scored_cells: set[str],
    nearby_observations: list[H3IndexedFeatureObservation],
    non_spatial_count: int,
    source_families_present: set[str],
    feature_families_present: set[str],
) -> list[DataGap]:
    from uts_signature.feature_engineering import EXPECTED_PUBLIC_SAMPLE_FEATURES
    from uts_signature.public_city_signature import EXPECTED_PUBLIC_SOURCE_FAMILIES

    gaps: list[DataGap] = []
    missing_cells = sorted(traversed_cells - scored_cells)
    if missing_cells:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="geospatial_context",
                gap=(
                    f"{len(missing_cells)} traversed H3 cell(s) had no coordinate-bearing "
                    "public sample observations."
                ),
                impact=(
                    "Unobserved route cells reduce confidence and are uncertainty, not "
                    "evidence of low exposure."
                ),
            )
        )
    if not nearby_observations:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="geospatial_context",
                gap="No coordinate-bearing observations were found near the route corridor.",
                impact=(
                    "Absence of nearby observations in the file-backed sample is "
                    "uncertainty, not evidence of low exposure."
                ),
            )
        )
    for family in sorted(set(EXPECTED_PUBLIC_SOURCE_FAMILIES) - source_families_present):
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="source_coverage",
                gap=f"{family} source family is missing from the route corridor.",
                impact="Missing source-family evidence lowers confidence and is not low exposure.",
            )
        )
    for feature_name in sorted(set(EXPECTED_PUBLIC_SAMPLE_FEATURES) - feature_families_present):
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="feature_coverage",
                gap=f"{feature_name} unavailable along the route corridor.",
                impact="Unavailable route feature evidence is a data gap, not zero exposure.",
            )
        )
    if non_spatial_count:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="geospatial_context",
                gap=(
                    f"{non_spatial_count} non-spatial observation(s) were preserved as "
                    "route context only."
                ),
                impact="Non-spatial observations do not inflate route scoring.",
            )
        )
    return gaps


def _segment_exposure(
    *,
    segment: RouteSegment,
    nearby_observations: list[H3IndexedFeatureObservation],
    cell_by_id: dict[str, H3CellSignatureResult],
) -> RouteSegmentExposure:
    segment_cells = [cell_by_id[cell] for cell in segment.traversed_h3_cells if cell in cell_by_id]
    vectors, raw_scores, final_scores, peak_cells = _aggregate_cell_scores(segment_cells)
    del vectors
    source_families = sorted({observation.source_family for observation in nearby_observations})
    feature_families = sorted({observation.feature_name for observation in nearby_observations})
    sparse = len(nearby_observations) < SPARSE_ROUTE_SEGMENT_OBSERVATION_THRESHOLD
    single_source = len(source_families) <= 1
    gaps: list[DataGap] = []
    if sparse:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="geospatial_context",
                gap=f"Route segment {segment.segment_index} has sparse nearby observations.",
                impact="Sparse route segments are uncertainty and reduce confidence.",
            )
        )
    if single_source:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="source_coverage",
                gap=(
                    f"Route segment {segment.segment_index} has single-source or no "
                    "nearby source-family evidence."
                ),
                impact="Single-source route segments are dampened and low confidence.",
            )
        )
    return RouteSegmentExposure(
        segment_index=segment.segment_index,
        start=segment.start,
        end=segment.end,
        distance_m=segment.distance_m,
        traversed_h3_cells=segment.traversed_h3_cells,
        scored_h3_cells=[cell.h3_cell for cell in segment_cells],
        nearby_observation_count=len(nearby_observations),
        source_families_present=source_families,
        feature_families_present=feature_families,
        raw_observed_scores=raw_scores,
        final_scores=final_scores,
        peak_h3_cells_by_vector=peak_cells,
        sparse_segment=sparse,
        single_source_segment=single_source,
        data_gaps=gaps,
        provenance_refs=sorted({observation.provenance_ref for observation in nearby_observations}),
        limitations=list(ROUTE_LIMITATIONS),
    )


def _route_confidence(
    *,
    cell_confidences: list[str],
    data_gap_count: int,
    cells_without_observations: int,
) -> str:
    if not cell_confidences:
        return "low"
    rank = min(_confidence_rank(confidence) for confidence in cell_confidences)
    if data_gap_count > 15 or cells_without_observations:
        rank = min(rank, 0)
    elif data_gap_count > 8:
        rank = min(rank, 1)
    return _confidence_from_rank(rank)


def score_public_sample_route(
    sample_path: Path,
    *,
    route: RouteInput,
    h3_resolution: int = 9,
    buffer_radius_m: float = 75,
) -> RouteExposureResult:
    """Score route exposure from governed file-backed public sample observations."""
    validate_route_input(
        route,
        h3_resolution=h3_resolution,
        buffer_radius_m=buffer_radius_m,
    )
    h3_resolution = validate_h3_resolution(h3_resolution)
    buffer_radius_m = float(buffer_radius_m)
    spatial = spatially_index_public_sample(sample_path, h3_resolution=h3_resolution)
    cell_scores = score_public_sample_h3_cells(sample_path, h3_resolution=h3_resolution)
    composed = compose_public_sample(sample_path)
    segments = _route_segments(route, h3_resolution)
    traversed_cells = sorted({cell for segment in segments for cell in segment.traversed_h3_cells})
    nearby_observations, nearby_by_segment = _near_route_observations(
        spatial.indexed_observations,
        segments,
        buffer_radius_m,
    )
    nearby_cells = {
        observation.h3_cell
        for observation in nearby_observations
        if observation.h3_cell
    }
    scoring_cell_ids = set(traversed_cells) | nearby_cells
    cell_by_id = {
        cell.h3_cell: cell
        for cell in cell_scores.cell_signatures
        if cell.h3_cell in scoring_cell_ids
    }
    scored_cells = [cell_by_id[cell] for cell in sorted(cell_by_id)]
    route_vectors, raw_scores, final_scores, peak_cells = _aggregate_cell_scores(scored_cells)
    source_families = sorted({observation.source_family for observation in nearby_observations})
    feature_families = sorted({observation.feature_name for observation in nearby_observations})
    route_gaps = _route_data_gaps(
        traversed_cells=set(traversed_cells),
        scored_cells=set(cell_by_id),
        nearby_observations=nearby_observations,
        non_spatial_count=len(spatial.non_spatial_observations),
        source_families_present=set(source_families),
        feature_families_present=set(feature_families),
    )
    segment_exposures = [
        _segment_exposure(
            segment=segment,
            nearby_observations=nearby_by_segment.get(segment.segment_index, []),
            cell_by_id=cell_by_id,
        )
        for segment in segments
    ]
    segment_gaps = [gap for segment in segment_exposures for gap in segment.data_gaps]
    data_gaps = [*route_gaps, *segment_gaps]
    cells_without_observations = sorted(set(traversed_cells) - set(cell_by_id))
    confidence = _route_confidence(
        cell_confidences=[cell.confidence for cell in scored_cells],
        data_gap_count=len(data_gaps),
        cells_without_observations=len(cells_without_observations),
    )
    top_cells = sorted(
        (
            {
                "h3_cell": cell.h3_cell,
                "observation_count": cell.observation_count,
                "source_families_present": cell.source_families_present,
                "max_final_score": max(cell.final_scores.values()) if cell.final_scores else 0.0,
                "feature_counts": cell.feature_counts,
            }
            for cell in scored_cells
        ),
        key=lambda item: item["max_final_score"],
        reverse=True,
    )[:5]
    top_drivers = [
        {
            "feature_name": feature_name,
            "observation_count": count,
            "source_families": sorted(
                {
                    observation.source_family
                    for observation in nearby_observations
                    if observation.feature_name == feature_name
                }
            ),
        }
        for feature_name, count in Counter(
            observation.feature_name for observation in nearby_observations
        ).most_common(8)
    ]
    provenance_refs = sorted({observation.provenance_ref for observation in nearby_observations})
    route_cell_coverage = RouteCellCoverage(
        h3_resolution=h3_resolution,
        traversed_h3_cells=traversed_cells,
        scored_h3_cells=sorted(cell_by_id),
        cells_without_observations=cells_without_observations,
        nearby_observation_count=len(nearby_observations),
        non_spatial_context_count=len(spatial.non_spatial_observations),
        source_families_present=source_families,
        feature_families_present=feature_families,
        sparse_segment_count=sum(segment.sparse_segment for segment in segment_exposures),
        single_source_segment_count=sum(
            segment.single_source_segment for segment in segment_exposures
        ),
        aggregation_rule=ROUTE_AGGREGATION_RULE,
        non_spatial_used_for_scoring=False,
    )
    run_metadata = RouteScoringRunMetadata(
        sample_path=sample_path.as_posix(),
        sample_layout_type=spatial.sample_layout_type,
        route_id=route.route_id,
        route_name=route.route_name,
        h3_resolution=h3_resolution,
        buffer_radius_m=buffer_radius_m,
        route_point_count=len(route.points),
        segment_count=len(segments),
        traversed_h3_cell_count=len(traversed_cells),
        scored_h3_cell_count=len(cell_by_id),
        nearby_observation_count=len(nearby_observations),
        non_spatial_context_count=len(spatial.non_spatial_observations),
        aggregation_rule=ROUTE_AGGREGATION_RULE,
    )
    return RouteExposureResult(
        route_id=route.route_id,
        route_name=route.route_name,
        route_points=route.points,
        h3_resolution=h3_resolution,
        buffer_radius_m=buffer_radius_m,
        traversed_h3_cells=traversed_cells,
        nearby_observation_count=len(nearby_observations),
        non_spatial_context_count=len(spatial.non_spatial_observations),
        source_families_present=source_families,
        feature_families_present=feature_families,
        raw_observed_scores=raw_scores,
        final_scores=final_scores,
        vectors=route_vectors,
        vanguard_factor_breakdown={
            vector: payload.get("factor_breakdown", {})
            for vector, payload in route_vectors.items()
        },
        confidence=confidence,
        confidence_assessment={
            "final_confidence": confidence,
            "cell_confidences": {
                cell.h3_cell: cell.confidence for cell in scored_cells
            },
            "reason": (
                "Route confidence is capped by traversed cell coverage, nearby "
                "observation coverage, sparse/single-source segments, and data gaps."
            ),
        },
        route_cell_coverage=route_cell_coverage,
        segment_exposures=segment_exposures,
        peak_h3_cells_by_vector=peak_cells,
        top_contributing_h3_cells=top_cells,
        top_drivers=top_drivers,
        data_gaps=data_gaps,
        limitations=list(ROUTE_LIMITATIONS),
        provenance_refs=provenance_refs,
        provenance={
            "sample_path": sample_path.as_posix(),
            "layout_type": spatial.sample_layout_type,
            "sources": composed_source_provenance(composed),
            "provenance_refs": provenance_refs,
            "non_spatial_used_for_scoring": False,
            "coverage_claim": "none",
            "not_live_fetched": True,
        },
        run_metadata=run_metadata,
    )


def route_score_payload(
    sample_path: Path,
    *,
    route_file: Path,
    h3_resolution: int = 9,
    buffer_radius_m: float = 75,
) -> dict[str, Any]:
    """Return a CLI-friendly route scoring payload."""
    route = load_route_file(route_file)
    result = score_public_sample_route(
        sample_path,
        route=route,
        h3_resolution=h3_resolution,
        buffer_radius_m=buffer_radius_m,
    )
    payload = result.model_dump()
    payload["route_metadata"] = {
        "route_id": result.route_id,
        "route_name": result.route_name,
        "route_point_count": len(result.route_points),
        "segment_count": len(result.segment_exposures),
    }
    return payload
