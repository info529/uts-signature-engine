"""Build UTS city signatures from validated local public-source samples."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from uts_signature.confidence import confidence_for_public_sample
from uts_signature.feature_engineering import (
    EXPECTED_PUBLIC_SAMPLE_FEATURES,
    ExtractedFeature,
    extract_gtfs_city_features,
    extract_osm_overture_city_features,
)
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
from uts_signature.sources.gtfs_adapter import (
    GTFSFeedSummary,
    is_gtfs_path,
    load_gtfs_feed,
)
from uts_signature.sources.import_workflow import build_import_report
from uts_signature.sources.manifest import manifest_metadata
from uts_signature.sources.osm_overture_adapter import load_osm_overture_features
from uts_signature.sources.provenance import provenance_summary
from uts_signature.sources.public_sample_loader import load_public_sample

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
    "telecommunications_public_data",
    "civic_open_data",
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


def _split_raw_files(raw_files: tuple[Path, ...]) -> tuple[tuple[Path, ...], tuple[Path, ...]]:
    osm_files: list[Path] = []
    gtfs_files: list[Path] = []
    for raw_file in raw_files:
        if is_gtfs_path(raw_file):
            gtfs_files.append(raw_file)
        else:
            osm_files.append(raw_file)
    return tuple(osm_files), tuple(gtfs_files)


def _load_source_features(
    raw_files: tuple[Path, ...],
    source_id: str,
) -> tuple[list[Any], list[GTFSFeedSummary], list[str]]:
    osm_files, gtfs_files = _split_raw_files(raw_files)
    source_features = load_osm_overture_features(osm_files) if osm_files else []
    gtfs_summaries = [
        load_gtfs_feed(gtfs_file, source_id=source_id)
        for gtfs_file in gtfs_files
    ]
    source_families: list[str] = []
    if source_features:
        source_families.append("geospatial_basemap")
    if gtfs_summaries:
        source_families.append("public_transit")
    return source_features, gtfs_summaries, source_families


def _gtfs_validation_payload(summaries: list[GTFSFeedSummary]) -> list[dict[str, Any]]:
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
        for summary in summaries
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
    sample = load_public_sample(sample_path)
    source_features, gtfs_summaries, source_families = _load_source_features(
        sample.raw_files,
        source_id=sample.manifest.source_id,
    )
    extracted, data_gaps = extract_osm_overture_city_features(
        source_features,
        source_id=sample.manifest.source_id,
    ) if source_features else ([], [])
    gtfs_observations = [
        observation
        for summary in gtfs_summaries
        for observation in summary.feature_observations
    ]
    gtfs_extracted, gtfs_gaps = extract_gtfs_city_features(
        gtfs_observations,
        source_id=sample.manifest.source_id,
    )
    extracted.extend(gtfs_extracted)
    data_gaps.extend(gtfs_gaps)
    return {
        "source_manifest": manifest_metadata(sample.manifest),
        "extracted_features": [feature.__dict__ for feature in extracted],
        "source_families_present": source_families,
        "gtfs_validation": _gtfs_validation_payload(gtfs_summaries),
        "data_gaps": [gap.model_dump() for gap in data_gaps],
        "not_live_fetched": True,
    }


def score_public_sample(sample_path: Path) -> dict[str, Any]:
    """Score a validated local public sample with provenance and data gaps."""
    sample = load_public_sample(sample_path)
    import_report = build_import_report(sample_path)
    source_features, gtfs_summaries, source_families = _load_source_features(
        sample.raw_files,
        source_id=sample.manifest.source_id,
    )
    extracted, feature_gaps = extract_osm_overture_city_features(
        source_features,
        source_id=sample.manifest.source_id,
    ) if source_features else ([], [])
    gtfs_observations = [
        observation
        for summary in gtfs_summaries
        for observation in summary.feature_observations
    ]
    gtfs_extracted, gtfs_gaps = extract_gtfs_city_features(
        gtfs_observations,
        source_id=sample.manifest.source_id,
    )
    extracted.extend(gtfs_extracted)
    feature_gaps.extend(gtfs_gaps)
    city_feature_set = CityFeatureSet(
        profile_id=sample_path.name,
        display_name=f"Public sample: {sample.manifest.source_name}",
        source_type="public_sample_file_backed",
        fixture_only=False,
        not_representative=True,
        provenance=(
            f"{sample.manifest.source_id}; retrieval_method="
            f"{sample.manifest.retrieval_method}; retrieval_date="
            f"{sample.manifest.retrieval_date}; source_families="
            f"{','.join(source_families)}"
        ),
        features=_city_features_from_extracted(extracted),
    )
    signature = score_city_feature_set(
        feature_set=city_feature_set,
        input_profile=sample_path.name,
        data_status="public_sample_file_backed",
        not_for_model_validation=True,
    )
    combined_gaps: list[DataGap] = [*feature_gaps, *signature.data_gaps]
    coverage, source_coverage, feature_coverage = _assess_public_sample_coverage(
        extracted=extracted,
        feature_gaps=feature_gaps,
        source_families=source_families or [sample.manifest.source_family],
        geographic_scope=sample.manifest.geographic_scope,
    )
    adjusted_vectors = _coverage_adjusted_vectors(
        signature.vectors,
        coverage=coverage,
        data_gaps=combined_gaps,
    )
    checksum_valid = not import_report.checksum_errors
    public_confidence = confidence_for_public_sample(
        base_confidence=signature.confidence,
        manifest_valid=import_report.manifest_valid,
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
        "manifest_valid": import_report.manifest_valid,
        "checksum_valid": checksum_valid,
        "reason": (
            "Manifest and checksum validity improve data integrity confidence, but "
            "analytic confidence remains capped by source diversity, feature-family "
            "coverage, geographic scope, and data gaps."
        ),
    }
    payload["fixture_only"] = city_feature_set.fixture_only
    payload["not_representative"] = city_feature_set.not_representative
    payload["source_manifest"] = manifest_metadata(sample.manifest)
    payload["checksum_status"] = {
        "manifest_valid": import_report.manifest_valid,
        "checksum_errors": list(import_report.checksum_errors),
        "raw_file_checksums": import_report.raw_file_checksums,
    }
    payload["extracted_features"] = [feature.__dict__ for feature in extracted]
    payload["source_families_present"] = source_families
    payload["gtfs_validation"] = _gtfs_validation_payload(gtfs_summaries)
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
    payload["provenance"] = {
        "sample_path": sample_path.as_posix(),
        "raw_files": [path.relative_to(sample_path).as_posix() for path in sample.raw_files],
        "source": provenance_summary(sample.manifest),
        "not_live_fetched": True,
        "coverage_note": (
            "Local public-sample file-backed run. Missing source feature families are "
            "reported as data gaps and are not treated as zero exposure."
        ),
        "source_families_present": source_families,
        "coverage_claim": "none",
    }
    payload["not_live_fetched"] = True
    return payload
