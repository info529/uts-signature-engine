"""Build UTS city signatures from validated local public-source samples."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from uts_signature.confidence import confidence_for_public_sample
from uts_signature.feature_engineering import ExtractedFeature
from uts_signature.schemas import (
    CityFeature,
    CityFeatureSet,
    CoverageAdjustedScore,
    CoverageAssessment,
    DataGap,
    FeatureFamilyCoverage,
    SourceFamilyCoverage,
)
from uts_signature.scoring import score_city_feature_set
from uts_signature.sources.composition import (
    ComposedPublicSample,
    compose_public_sample,
    composed_source_provenance,
    inspect_public_sample,
)
from uts_signature.sources.provenance import provenance_summary

FEATURE_TO_SCORE_INPUT: dict[str, tuple[str, str, str]] = {
    "building_density": (
        "visual_physical",
        "geospatial_context",
        "Public building footprint indicators shape visible physical context.",
    ),
    "road_intersection_density": (
        "travel",
        "networks_infrastructure",
        "Public road intersection indicators shape travel network exposure.",
    ),
    "transit_stop_density": (
        "travel",
        "geospatial_context",
        "Public transit stop indicators shape city travel exposure.",
    ),
    "rail_station_proximity": (
        "travel",
        "activity_pattern",
        "Public rail station indicators suggest scheduled travel infrastructure.",
    ),
    "airport_proximity": (
        "travel",
        "networks_infrastructure",
        "Public airport indicators suggest aviation-linked travel infrastructure.",
    ),
    "port_proximity": (
        "travel",
        "geospatial_context",
        "Public port indicators suggest maritime travel or trade context.",
    ),
    "hotel_density": (
        "travel",
        "visibility",
        "Public hotel indicators suggest visitor-service travel context.",
    ),
    "atm_bank_density": (
        "cyber_financial",
        "user_identity_data",
        "Public bank and ATM indicators suggest account-linked service surfaces.",
    ),
    "commercial_poi_density": (
        "cyber_financial",
        "networks_infrastructure",
        "Public commercial POI indicators suggest transaction infrastructure.",
    ),
    "public_wifi_proxy_density": (
        "electronic_signals",
        "networks_infrastructure",
        "Public connectivity indicators suggest signal infrastructure presence.",
    ),
    "camera_indicator_density": (
        "visual_physical",
        "visibility",
        "Public camera metadata indicators suggest visible public-space observation assets.",
    ),
    "traffic_sensor_indicator_density": (
        "travel",
        "devices_artifacts",
        "Public traffic sensor indicators suggest travel-related infrastructure artifacts.",
    ),
    "government_facility_proximity": (
        "visual_physical",
        "user_identity_data",
        "Public civic facility indicators suggest identity-linked service touchpoints.",
    ),
    "public_event_venue_density": (
        "visual_physical",
        "activity_pattern",
        "Public event venue indicators suggest repeatable public gathering patterns.",
    ),
    "parking_or_toll_infrastructure_density": (
        "travel",
        "devices_artifacts",
        "Public parking or toll indicators suggest travel artifact infrastructure.",
    ),
    "public_facility_density": (
        "visual_physical",
        "networks_infrastructure",
        "Public facility metadata indicators suggest civic infrastructure context.",
    ),
    "civic_infrastructure_indicator_density": (
        "visual_physical",
        "geospatial_context",
        "Public civic infrastructure metadata indicates documented public assets.",
    ),
    "gtfs_stop_count": (
        "travel",
        "geospatial_context",
        "GTFS stop counts describe public transit stop coverage.",
    ),
    "gtfs_route_count": (
        "travel",
        "networks_infrastructure",
        "GTFS route counts describe public transit network structure.",
    ),
    "gtfs_trip_count": (
        "travel",
        "activity_pattern",
        "GTFS trip counts describe scheduled public transit activity structure.",
    ),
    "gtfs_service_days_present": (
        "travel",
        "retention_resolution",
        "GTFS service calendars describe schedule structure availability.",
    ),
    "gtfs_transfer_proxy_count": (
        "travel",
        "networks_infrastructure",
        "GTFS transfer proxy counts describe repeated stop or station groupings.",
    ),
    "gtfs_transit_coverage_indicator": (
        "visual_physical",
        "geospatial_context",
        "GTFS static feed completeness indicates public transit coverage context.",
    ),
}

EXPECTED_PUBLIC_SOURCE_FAMILIES: tuple[str, ...] = (
    "geospatial_basemap",
    "public_transit",
    "city_open_data",
    "telecommunications_public_data",
    "contextual_public_data",
)


def _ratio(observed: int, expected: int) -> float:
    if expected <= 0:
        return 0.0
    return max(0.0, min(1.0, observed / expected))


def _geographic_scope_factor(scope: str) -> tuple[float, str]:
    scope_lower = scope.lower()
    if any(marker in scope_lower for marker in ("tiny", "small", "bbox", "square")):
        return 0.35, (
            "Geographic scope is a small local extract; local feature intensity does "
            "not represent city-level coverage."
        )
    if any(marker in scope_lower for marker in ("citywide", "whole city", "countywide")):
        return 0.85, "Geographic scope is broader but still limited by source coverage."
    return 0.55, "Geographic scope is documented but not broad enough for high confidence."


def _coverage_cap(coverage_ratio: float, source_coverage_ratio: float) -> str:
    if source_coverage_ratio < 0.4 or coverage_ratio < 0.35:
        return "low"
    if coverage_ratio < 0.6:
        return "low-medium"
    if coverage_ratio < 0.78:
        return "medium"
    return "medium-high"


def _assess_public_sample_coverage(
    *,
    extracted: list[ExtractedFeature],
    feature_gaps: list[DataGap],
    source_families: list[str],
    geographic_scope: str,
) -> tuple[CoverageAssessment, SourceFamilyCoverage, FeatureFamilyCoverage]:
    from uts_signature.feature_engineering import EXPECTED_PUBLIC_SAMPLE_FEATURES

    observed_families = sorted({feature.feature_name for feature in extracted})
    expected_families = list(EXPECTED_PUBLIC_SAMPLE_FEATURES)
    missing_families = sorted(set(expected_families) - set(observed_families))
    source_present = sorted(set(source_families))
    source_missing = sorted(set(EXPECTED_PUBLIC_SOURCE_FAMILIES) - set(source_present))
    feature_ratio = _ratio(len(observed_families), len(expected_families))
    source_ratio = _ratio(len(source_present), len(EXPECTED_PUBLIC_SOURCE_FAMILIES))
    geographic_factor, geographic_note = _geographic_scope_factor(geographic_scope)
    gap_penalty = min(0.25, len(feature_gaps) * 0.015)
    coverage_ratio = max(
        0.05,
        min(
            1.0,
            feature_ratio * 0.45
            + source_ratio * 0.35
            + geographic_factor * 0.2
            - gap_penalty,
        ),
    )
    dampening_reason = (
        "Coverage dampening applied because this is a file-backed public sample with "
        f"{len(source_present)} of {len(EXPECTED_PUBLIC_SOURCE_FAMILIES)} expected "
        f"source families and {len(observed_families)} of {len(expected_families)} "
        "expected feature families. Missing data is unknown, not low exposure."
    )
    source_coverage = SourceFamilyCoverage(
        expected_source_families=list(EXPECTED_PUBLIC_SOURCE_FAMILIES),
        source_families_present=source_present,
        source_families_missing=source_missing,
        coverage_ratio=source_ratio,
    )
    feature_coverage = FeatureFamilyCoverage(
        expected_feature_families=expected_families,
        observed_feature_families=observed_families,
        missing_feature_families=missing_families,
        coverage_ratio=feature_ratio,
    )
    assessment = CoverageAssessment(
        observed_feature_count=len(extracted),
        expected_feature_families=expected_families,
        observed_feature_families=observed_families,
        missing_feature_families=missing_families,
        source_families_present=source_present,
        source_families_missing=source_missing,
        geographic_scope_note=geographic_note,
        coverage_ratio=coverage_ratio,
        coverage_confidence_cap=_coverage_cap(coverage_ratio, source_ratio),
        dampening_factor=coverage_ratio,
        dampening_reason=dampening_reason,
    )
    return assessment, source_coverage, feature_coverage


def _gtfs_validation_payload(composed: ComposedPublicSample) -> list[dict[str, Any]]:
    return [
        {
            "valid": True,
            "source_path": summary.source_path,
            "source_family": summary.source_family,
            "source_type": summary.source_type,
            "required_files_present": list(summary.required_files_present),
            "optional_files_present": list(summary.optional_files_present),
            "stop_count": summary.stop_count,
            "route_count": summary.route_count,
            "trip_count": summary.trip_count,
            "service_days_present": summary.service_days_present,
            "transfer_proxy_count": summary.transfer_proxy_count,
            "not_live_fetched": True,
        }
        for summary in composed.gtfs_summaries
    ]


def _city_open_data_validation_payload(composed: ComposedPublicSample) -> list[dict[str, Any]]:
    return [
        {
            "valid": True,
            "source_files": list(summary.source_files),
            "source_family": summary.source_family,
            "source_type": summary.source_type,
            "dataset_type": summary.dataset_type,
            "record_count": summary.record_count,
            "warnings": list(summary.warnings),
            "not_live_fetched": True,
        }
        for summary in composed.city_open_data_summaries
    ]


def _vector_data_gaps(vector: str, gaps: list[DataGap]) -> list[DataGap]:
    return [
        gap
        for gap in gaps
        if gap.vector in {vector, "public_sample", "all_vectors"}
    ]


def _coverage_adjusted_vectors(
    vectors: dict[str, Any],
    coverage: CoverageAssessment,
    data_gaps: list[DataGap],
) -> dict[str, Any]:
    adjusted: dict[str, Any] = {}
    for vector, vector_score in vectors.items():
        raw_score = float(vector_score.score)
        dampening_factor = coverage.dampening_factor
        dampening_reason = coverage.dampening_reason
        if vector == "radr_fusion":
            source_ratio = _ratio(
                len(coverage.source_families_present),
                len(coverage.source_families_present) + len(coverage.source_families_missing),
            )
            dampening_factor = max(0.02, dampening_factor * min(0.6, source_ratio + 0.1))
            dampening_reason = (
                f"{coverage.dampening_reason} RADR/fusion is additionally dampened "
                "because cross-source corroboration is sparse."
            )
        coverage_adjusted = max(0.0, min(100.0, raw_score * dampening_factor))
        vector_gap_list = _vector_data_gaps(vector, data_gaps)
        coverage_score = CoverageAdjustedScore(
            vector=vector,
            raw_observed_score=raw_score,
            coverage_adjusted_score=coverage_adjusted,
            final_score=coverage_adjusted,
            dampening_factor=dampening_factor,
            dampening_reason=dampening_reason,
            factor_breakdown=vector_score.factors,
            data_gaps=vector_gap_list,
        )
        payload = vector_score.model_dump()
        payload.update(coverage_score.model_dump())
        payload["score"] = coverage_adjusted
        adjusted[vector] = payload
    return adjusted


def _coverage_explanations(
    coverage: CoverageAssessment,
    source_coverage: SourceFamilyCoverage,
    feature_coverage: FeatureFamilyCoverage,
) -> dict[str, Any]:
    return {
        "top_dampening_reasons": [
            coverage.dampening_reason,
            coverage.geographic_scope_note,
            "Single-source OSM evidence cannot establish broad RADR/fusion confidence.",
        ],
        "missing_feature_families": feature_coverage.missing_feature_families,
        "missing_source_families": source_coverage.source_families_missing,
        "interpretation_notes": [
            (
                "High raw local density can identify observed public map intensity, but "
                "it does not equal a complete UTS exposure score."
            ),
            (
                "Unavailable source and feature families are treated as uncertainty and "
                "data gaps, not as evidence of low exposure."
            ),
        ],
    }


def _city_features_from_extracted(features: list[ExtractedFeature]) -> list[CityFeature]:
    city_features: list[CityFeature] = []
    for feature in features:
        mapping = FEATURE_TO_SCORE_INPUT.get(feature.feature_name)
        if mapping is None:
            continue
        vector, factor, summary = mapping
        city_features.append(
            CityFeature(
                name=feature.feature_name,
                vector=vector,
                factor=factor,
                value=feature.value,
                summary=f"{summary} {feature.coverage_notes}",
                source=feature.source_provenance,
            )
        )
    return city_features


def extract_public_sample_features(sample_path: Path) -> dict[str, Any]:
    """Validate and extract local public-sample features."""
    composed = compose_public_sample(sample_path)
    return {
        "sample_layout_type": composed.layout_type,
        "sample_manifest": composed.sample_manifest,
        "source_manifests": [
            source.manifest.model_dump() for source in composed.sources
        ],
        "source_manifest": composed.sources[0].manifest.model_dump(),
        "source_feature_observations": [
            feature.__dict__ for feature in composed.extracted_features
        ],
        "extracted_features": [
            feature.__dict__ for feature in composed.aggregated_features
        ],
        "aggregation_warnings": list(composed.aggregation_warnings),
        "source_families_present": list(composed.source_families_present),
        "source_families_missing": list(composed.source_families_missing),
        "gtfs_validation": _gtfs_validation_payload(composed),
        "city_open_data_validation": _city_open_data_validation_payload(composed),
        "data_gaps": [gap.model_dump() for gap in composed.data_gaps],
        "not_live_fetched": True,
    }


def score_public_sample(sample_path: Path) -> dict[str, Any]:
    """Score a validated local public sample with provenance and data gaps."""
    composed = compose_public_sample(sample_path)
    primary_manifest = composed.sources[0].manifest
    manifest_valid = all(source.import_report.manifest_valid for source in composed.sources)
    checksum_valid = all(not source.import_report.checksum_errors for source in composed.sources)
    city_feature_set = CityFeatureSet(
        profile_id=sample_path.name,
        display_name=(
            f"Public sample: "
            f"{composed.sample_manifest.get('sample_id', sample_path.name)}"
        ),
        source_type="public_sample_file_backed",
        fixture_only=False,
        not_representative=True,
        provenance=(
            f"{sample_path.name}; layout={composed.layout_type}; source_families="
            f"{','.join(composed.source_families_present)}"
        ),
        features=_city_features_from_extracted(list(composed.aggregated_features)),
    )
    signature = score_city_feature_set(
        feature_set=city_feature_set,
        input_profile=sample_path.name,
        data_status="public_sample_file_backed",
        not_for_model_validation=True,
    )
    combined_gaps: list[DataGap] = [*composed.data_gaps, *signature.data_gaps]
    coverage, source_coverage, feature_coverage = _assess_public_sample_coverage(
        extracted=list(composed.aggregated_features),
        feature_gaps=list(composed.data_gaps),
        source_families=list(composed.source_families_present),
        geographic_scope=str(
            composed.sample_manifest.get("geographic_scope")
            or primary_manifest.geographic_scope
        ),
    )
    adjusted_vectors = _coverage_adjusted_vectors(
        signature.vectors,
        coverage=coverage,
        data_gaps=combined_gaps,
    )
    public_confidence = confidence_for_public_sample(
        base_confidence=signature.confidence,
        manifest_valid=manifest_valid,
        checksum_valid=checksum_valid,
        coverage_confidence_cap=coverage.coverage_confidence_cap,
        feature_coverage_ratio=feature_coverage.coverage_ratio,
        source_coverage_ratio=source_coverage.coverage_ratio,
        data_gap_count=len(combined_gaps),
    )
    payload = signature.model_dump()
    payload["vectors"] = adjusted_vectors
    payload["confidence"] = public_confidence
    payload["confidence_assessment"] = {
        "base_confidence": signature.confidence,
        "final_confidence": public_confidence,
        "coverage_confidence_cap": coverage.coverage_confidence_cap,
        "manifest_valid": manifest_valid,
        "checksum_valid": checksum_valid,
        "reason": (
            "Manifest and checksum validity improve data integrity confidence, but "
            "analytic confidence remains capped by source diversity, feature-family "
            "coverage, geographic scope, and data gaps."
        ),
    }
    payload["fixture_only"] = city_feature_set.fixture_only
    payload["not_representative"] = city_feature_set.not_representative
    payload["sample_layout_type"] = composed.layout_type
    payload["sample_manifest"] = composed.sample_manifest
    payload["source_manifests"] = [
        source.manifest.model_dump() for source in composed.sources
    ]
    payload["source_manifest"] = primary_manifest.model_dump()
    payload["checksum_status"] = {
        "manifest_valid": manifest_valid,
        "checksum_errors": [
            error
            for source in composed.sources
            for error in source.import_report.checksum_errors
        ],
        "raw_file_checksums_by_source": {
            source.manifest.source_family: source.import_report.raw_file_checksums
            for source in composed.sources
        },
    }
    payload["source_feature_observations"] = [
        feature.__dict__ for feature in composed.extracted_features
    ]
    payload["extracted_features"] = [
        feature.__dict__ for feature in composed.aggregated_features
    ]
    payload["aggregation_warnings"] = list(composed.aggregation_warnings)
    payload["source_families_present"] = list(composed.source_families_present)
    payload["source_families_missing"] = list(composed.source_families_missing)
    payload["gtfs_validation"] = _gtfs_validation_payload(composed)
    payload["city_open_data_validation"] = _city_open_data_validation_payload(composed)
    payload["coverage_assessment"] = coverage.model_dump()
    payload["source_family_coverage"] = source_coverage.model_dump()
    payload["feature_family_coverage"] = feature_coverage.model_dump()
    payload["coverage_explanations"] = _coverage_explanations(
        coverage,
        source_coverage,
        feature_coverage,
    )
    payload["vanguard_factor_breakdown"] = {
        vector: vector_payload["factor_breakdown"]
        for vector, vector_payload in adjusted_vectors.items()
    }
    payload["data_gaps"] = [gap.model_dump() for gap in combined_gaps]
    source_provenance_by_family = composed_source_provenance(composed)
    payload["provenance"] = {
        "sample_path": sample_path.as_posix(),
        "layout_type": composed.layout_type,
        "sample_manifest": composed.sample_manifest,
        "sources": source_provenance_by_family,
        "raw_files": [
            path.relative_to(source.source_path).as_posix()
            for source in composed.sources
            for path in source.raw_files
        ],
        "source": provenance_summary(primary_manifest),
        "not_live_fetched": True,
        "coverage_note": (
            "Local public-sample file-backed run. Missing source feature families are "
            "reported as data gaps and are not treated as zero exposure."
        ),
        "source_families_present": list(composed.source_families_present),
        "coverage_claim": "none",
    }
    payload["not_live_fetched"] = True
    return payload


def inspect_public_sample_layout(sample_path: Path) -> dict[str, Any]:
    """Inspect local public-sample layout and source governance readiness."""
    return inspect_public_sample(sample_path)
