"""Point-radius queries over governed file-backed public samples."""

from __future__ import annotations

from collections import Counter
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from typing import Any

from uts_signature.confidence import confidence_for_public_sample
from uts_signature.feature_engineering import EXPECTED_PUBLIC_SAMPLE_FEATURES, ExtractedFeature
from uts_signature.h3_grid import validate_h3_resolution
from uts_signature.public_city_signature import (
    _assess_public_sample_coverage,
    _city_features_from_extracted,
    _coverage_adjusted_vectors,
)
from uts_signature.schemas import (
    CityFeatureSet,
    DataGap,
    H3IndexedFeatureObservation,
    NearbyFeatureObservation,
    PointRadiusInput,
    PointRadiusQueryResult,
    PointRadiusSignatureResult,
)
from uts_signature.scoring import score_city_feature_set
from uts_signature.sources.composition import compose_public_sample, composed_source_provenance
from uts_signature.spatial_indexing import spatially_index_public_sample

EARTH_RADIUS_M = 6_371_000.0
LOCAL_FEATURE_NORMALIZATION_COUNT = 10
POINT_RADIUS_LIMITATIONS: tuple[str, ...] = (
    "Point-radius scoring only uses observations already present in governed local "
    "public sample files.",
    "No live lookup, live geocoding, API fetching, or protected scraping occurs.",
    "The score estimates local public-source feature exposure only; it is not "
    "surveillance coverage.",
    "Missing observations or source families are uncertainty and data gaps, not low "
    "exposure evidence.",
    "Non-spatial observations are preserved as context and do not inflate local "
    "point-radius scores.",
    "Cell-level UTS scoring, dynamic map UI, Bayesian modeling, factor graphs, and "
    "knowledge graph logic remain deferred.",
)


class PointRadiusError(ValueError):
    """Raised when a point-radius query is invalid."""


def validate_point_radius_input(
    *,
    query_lat: float,
    query_lon: float,
    radius_m: float,
    h3_resolution: int,
) -> PointRadiusInput:
    """Validate point-radius query parameters."""
    try:
        query_lat = float(query_lat)
        query_lon = float(query_lon)
        radius_m = float(radius_m)
    except (TypeError, ValueError) as exc:
        raise PointRadiusError("Point-radius coordinates and radius must be numeric.") from exc
    if query_lat < -90 or query_lat > 90:
        raise PointRadiusError(f"Latitude must be between -90 and 90; got {query_lat}.")
    if query_lon < -180 or query_lon > 180:
        raise PointRadiusError(f"Longitude must be between -180 and 180; got {query_lon}.")
    if radius_m <= 0:
        raise PointRadiusError(f"Radius must be greater than 0 meters; got {radius_m}.")
    return PointRadiusInput(
        query_lat=query_lat,
        query_lon=query_lon,
        radius_m=radius_m,
        h3_resolution=validate_h3_resolution(h3_resolution),
    )


def haversine_distance_m(
    lat_a: float,
    lon_a: float,
    lat_b: float,
    lon_b: float,
) -> float:
    """Return transparent great-circle distance in meters."""
    lat_1 = radians(lat_a)
    lat_2 = radians(lat_b)
    delta_lat = radians(lat_b - lat_a)
    delta_lon = radians(lon_b - lon_a)
    a = sin(delta_lat / 2) ** 2 + cos(lat_1) * cos(lat_2) * sin(delta_lon / 2) ** 2
    return 2 * EARTH_RADIUS_M * asin(sqrt(a))


def _nearby_observation(
    observation: H3IndexedFeatureObservation,
    *,
    distance_m: float,
) -> NearbyFeatureObservation:
    if observation.latitude is None or observation.longitude is None:
        raise PointRadiusError("Nearby observations must have coordinates.")
    return NearbyFeatureObservation(
        feature_name=observation.feature_name,
        source_family=observation.source_family,
        source_provenance=observation.source_provenance,
        provenance_ref=observation.provenance_ref,
        h3_cell=observation.h3_cell,
        latitude=observation.latitude,
        longitude=observation.longitude,
        distance_m=distance_m,
        geometry_handling=observation.geometry_handling,
        limitations=observation.limitations,
    )


def _feature_value(count: int) -> float:
    if count <= 0:
        return 0.0
    return min(1.0, count / LOCAL_FEATURE_NORMALIZATION_COUNT)


def _selected_features(
    observations: list[NearbyFeatureObservation],
) -> list[ExtractedFeature]:
    features: list[ExtractedFeature] = []
    for feature_name, count in sorted(Counter(item.feature_name for item in observations).items()):
        provenances = sorted(
            {
                observation.source_provenance
                for observation in observations
                if observation.feature_name == feature_name
            }
        )
        min_distance = min(
            observation.distance_m
            for observation in observations
            if observation.feature_name == feature_name
        )
        features.append(
            ExtractedFeature(
                feature_name=feature_name,
                value=_feature_value(count),
                units="normalized_count_within_point_radius",
                source_provenance=",".join(provenances),
                coverage_notes=(
                    f"Derived from {count} coordinate-bearing observation(s) within "
                    f"the query radius; nearest observation is {min_distance:.1f} m "
                    "from the query point. Non-spatial aggregates are excluded."
                ),
            )
        )
    return features


def _query_data_gaps(
    *,
    selected_feature_names: set[str],
    selected_source_families: set[str],
    all_source_families: set[str],
    nearby_count: int,
    non_spatial_count: int,
) -> list[DataGap]:
    gaps: list[DataGap] = []
    if nearby_count == 0:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="geospatial_context",
                gap="No coordinate-bearing observations were found within the query radius.",
                impact=(
                    "Absence of nearby observations in the file-backed sample is "
                    "uncertainty, not evidence of low exposure."
                ),
            )
        )
    for family in sorted(all_source_families - selected_source_families):
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="source_coverage",
                gap=f"{family} source family has no coordinate-bearing observations within radius.",
                impact=(
                    "Missing local source-family evidence lowers confidence and is "
                    "not treated as low exposure."
                ),
            )
        )
    for feature_name in sorted(set(EXPECTED_PUBLIC_SAMPLE_FEATURES) - selected_feature_names):
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="feature_coverage",
                gap=f"{feature_name} unavailable within the point-radius query.",
                impact=(
                    "Unavailable local feature family is treated as a data gap, not "
                    "zero exposure."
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
                    "context only."
                ),
                impact=(
                    "Source-level aggregates and missing-geometry records do not "
                    "inflate local point-radius scoring."
                ),
            )
        )
    return gaps


def query_public_sample_point_radius(
    sample_path: Path,
    *,
    query_lat: float,
    query_lon: float,
    radius_m: float,
    h3_resolution: int = 9,
) -> PointRadiusQueryResult:
    """Select coordinate-bearing public-sample observations within a radius."""
    query = validate_point_radius_input(
        query_lat=query_lat,
        query_lon=query_lon,
        radius_m=radius_m,
        h3_resolution=h3_resolution,
    )
    spatial = spatially_index_public_sample(
        sample_path,
        h3_resolution=query.h3_resolution,
    )
    nearby: list[NearbyFeatureObservation] = []
    for observation in spatial.indexed_observations:
        if observation.latitude is None or observation.longitude is None:
            continue
        distance_m = haversine_distance_m(
            query.query_lat,
            query.query_lon,
            observation.latitude,
            observation.longitude,
        )
        if distance_m <= query.radius_m:
            nearby.append(_nearby_observation(observation, distance_m=distance_m))

    selected_features = dict(sorted(Counter(item.feature_name for item in nearby).items()))
    selected_source_families = sorted({item.source_family for item in nearby})
    data_gaps = _query_data_gaps(
        selected_feature_names=set(selected_features),
        selected_source_families=set(selected_source_families),
        all_source_families=set(spatial.source_families_present),
        nearby_count=len(nearby),
        non_spatial_count=len(spatial.non_spatial_observations),
    )
    return PointRadiusQueryResult(
        query_lat=query.query_lat,
        query_lon=query.query_lon,
        radius_m=query.radius_m,
        h3_resolution=query.h3_resolution,
        sample_path=sample_path.as_posix(),
        sample_layout_type=spatial.sample_layout_type,
        source_families_present=spatial.source_families_present,
        nearby_observation_count=len(nearby),
        non_spatial_observation_count=len(spatial.non_spatial_observations),
        selected_source_families=selected_source_families,
        selected_features=selected_features,
        nearby_observations=nearby,
        non_spatial_observations=spatial.non_spatial_observations,
        data_gaps=data_gaps,
        limitations=list(POINT_RADIUS_LIMITATIONS),
        provenance_refs=sorted({observation.provenance_ref for observation in nearby}),
    )


def score_public_sample_point_radius(
    sample_path: Path,
    *,
    query_lat: float,
    query_lon: float,
    radius_m: float,
    h3_resolution: int = 9,
) -> PointRadiusSignatureResult:
    """Score local public-source feature exposure around a query point."""
    query_result = query_public_sample_point_radius(
        sample_path,
        query_lat=query_lat,
        query_lon=query_lon,
        radius_m=radius_m,
        h3_resolution=h3_resolution,
    )
    query = PointRadiusInput(
        query_lat=query_result.query_lat,
        query_lon=query_result.query_lon,
        radius_m=query_result.radius_m,
        h3_resolution=query_result.h3_resolution,
    )
    composed = compose_public_sample(sample_path)
    manifest_valid = all(source.import_report.manifest_valid for source in composed.sources)
    checksum_valid = all(not source.import_report.checksum_errors for source in composed.sources)
    selected_extracted = _selected_features(query_result.nearby_observations)
    city_feature_set = CityFeatureSet(
        profile_id=f"{sample_path.name}:point_radius",
        display_name=f"Point-radius public sample: {sample_path.name}",
        source_type="public_sample_point_radius_file_backed",
        fixture_only=False,
        not_representative=True,
        provenance=(
            f"{sample_path.name}; point_radius=lat:{query.query_lat},lon:{query.query_lon},"
            f"radius_m:{query.radius_m}; source_families="
            f"{','.join(query_result.selected_source_families)}"
        ),
        features=_city_features_from_extracted(selected_extracted),
    )
    signature = score_city_feature_set(
        feature_set=city_feature_set,
        input_profile=f"{sample_path.name}:point_radius",
        data_status="public_sample_point_radius_file_backed",
        not_for_model_validation=True,
    )
    coverage, source_coverage, feature_coverage = _assess_public_sample_coverage(
        extracted=selected_extracted,
        feature_gaps=query_result.data_gaps,
        source_families=query_result.selected_source_families,
        geographic_scope=f"point-radius query with radius_m={query.radius_m}",
    )
    combined_gaps = [*query_result.data_gaps, *signature.data_gaps]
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
    return PointRadiusSignatureResult(
        query=query,
        query_result=query_result,
        vectors=adjusted_vectors,
        confidence=confidence,
        confidence_assessment={
            "base_confidence": signature.confidence,
            "final_confidence": confidence,
            "coverage_confidence_cap": coverage.coverage_confidence_cap,
            "manifest_valid": manifest_valid,
            "checksum_valid": checksum_valid,
            "reason": (
                "Point-radius confidence is capped by local feature-family coverage, "
                "selected source-family coverage, manifest/checksum status, and data gaps."
            ),
        },
        coverage_assessment=coverage,
        source_family_coverage=source_coverage,
        feature_family_coverage=feature_coverage,
        vanguard_factor_breakdown={
            vector: vector_payload["factor_breakdown"]
            for vector, vector_payload in adjusted_vectors.items()
        },
        spatial_coverage_summary={
            "nearby_observation_count": query_result.nearby_observation_count,
            "non_spatial_context_count": query_result.non_spatial_observation_count,
            "selected_source_families": query_result.selected_source_families,
            "selected_features": query_result.selected_features,
            "non_spatial_used_for_scoring": False,
            "coverage_claim": "none",
        },
        data_gaps=combined_gaps,
        limitations=list(POINT_RADIUS_LIMITATIONS),
        provenance={
            "sample_path": sample_path.as_posix(),
            "layout_type": query_result.sample_layout_type,
            "sources": composed_source_provenance(composed),
            "provenance_refs": query_result.provenance_refs,
            "not_live_fetched": True,
            "coverage_claim": "none",
        },
    )


def point_radius_payload(
    sample_path: Path,
    *,
    query_lat: float,
    query_lon: float,
    radius_m: float,
    h3_resolution: int = 9,
) -> dict[str, Any]:
    """Return a CLI-friendly point-radius scoring payload."""
    result = score_public_sample_point_radius(
        sample_path,
        query_lat=query_lat,
        query_lon=query_lon,
        radius_m=radius_m,
        h3_resolution=h3_resolution,
    )
    payload = result.model_dump()
    payload["query_point"] = {
        "lat": result.query.query_lat,
        "lon": result.query.query_lon,
    }
    payload["radius_m"] = result.query.radius_m
    payload["sample_layout_type"] = result.query_result.sample_layout_type
    payload["source_families_present"] = result.query_result.source_families_present
    payload["nearby_observation_count"] = result.query_result.nearby_observation_count
    payload["non_spatial_context_count"] = result.query_result.non_spatial_observation_count
    payload["selected_feature_summary"] = result.query_result.selected_features
    return payload
