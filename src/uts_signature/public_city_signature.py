"""Build UTS city signatures from validated local public-source samples."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from uts_signature.feature_engineering import (
    ExtractedFeature,
    extract_osm_overture_city_features,
)
from uts_signature.schemas import CityFeature, CityFeatureSet, DataGap
from uts_signature.scoring import score_city_feature_set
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
    """Validate and extract local OSM/Overture public-sample features."""
    sample = load_public_sample(sample_path)
    source_features = load_osm_overture_features(sample.raw_files)
    extracted, data_gaps = extract_osm_overture_city_features(
        source_features,
        source_id=sample.manifest.source_id,
    )
    return {
        "source_manifest": manifest_metadata(sample.manifest),
        "extracted_features": [feature.__dict__ for feature in extracted],
        "data_gaps": [gap.model_dump() for gap in data_gaps],
        "not_live_fetched": True,
    }


def score_public_sample(sample_path: Path) -> dict[str, Any]:
    """Score a validated local public sample with provenance and data gaps."""
    sample = load_public_sample(sample_path)
    import_report = build_import_report(sample_path)
    source_features = load_osm_overture_features(sample.raw_files)
    extracted, feature_gaps = extract_osm_overture_city_features(
        source_features,
        source_id=sample.manifest.source_id,
    )
    city_feature_set = CityFeatureSet(
        profile_id=sample_path.name,
        display_name=f"Public sample: {sample.manifest.source_name}",
        source_type="public_sample_file_backed",
        fixture_only=False,
        not_representative=True,
        provenance=(
            f"{sample.manifest.source_id}; retrieval_method="
            f"{sample.manifest.retrieval_method}; retrieval_date="
            f"{sample.manifest.retrieval_date}"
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
    payload = signature.model_dump()
    payload["fixture_only"] = city_feature_set.fixture_only
    payload["not_representative"] = city_feature_set.not_representative
    payload["source_manifest"] = manifest_metadata(sample.manifest)
    payload["checksum_status"] = {
        "manifest_valid": import_report.manifest_valid,
        "checksum_errors": list(import_report.checksum_errors),
        "raw_file_checksums": import_report.raw_file_checksums,
    }
    payload["extracted_features"] = [feature.__dict__ for feature in extracted]
    payload["vanguard_factor_breakdown"] = {
        vector: {
            factor: factor_score.model_dump()
            for factor, factor_score in vector_score.factors.items()
        }
        for vector, vector_score in signature.vectors.items()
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
        "coverage_claim": "none",
    }
    payload["not_live_fetched"] = True
    return payload
