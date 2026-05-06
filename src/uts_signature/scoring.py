"""Transparent weighted scoring for Phase 01 city baseline signatures."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from uts_signature.confidence import confidence_for_city_baseline, confidence_from_feature_count
from uts_signature.explanations import data_gaps_for_features, top_factor_drivers, vector_drivers
from uts_signature.schemas import (
    CityFeatureSet,
    CitySignatureInput,
    CitySignatureResult,
    ModelRunMetadata,
    SignatureScore,
    VanguardFactorScore,
    VectorScore,
    VectorSignatureScore,
)
from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FEATURES_PATH = ROOT / "data/samples/test_fixtures/city_feature_fixtures.json"
DEFAULT_WEIGHTS_PATH = ROOT / "configs/scoring_weights.yaml"
PRIMARY_VECTORS = tuple(vector for vector in UTS_VECTORS if vector != "radr_fusion")
DEPRECATED_PROFILE_ALIASES: dict[str, str] = {
    "baseline_metro": "test_fixture_baseline",
    "transit_hub_city": "test_fixture_transit_hub",
    "commercial_border_city": "test_fixture_commercial_crossing",
}


def _bounded_score(value: float) -> float:
    return max(0.0, min(100.0, float(value)))


def _load_weights(path: Path = DEFAULT_WEIGHTS_PATH) -> dict[str, Any]:
    return yaml.safe_load(path.read_text()) or {}


def load_city_feature_sets(path: Path = DEFAULT_FEATURES_PATH) -> dict[str, CityFeatureSet]:
    """Load test-only fixture profiles from the repository fixture file."""
    payload = json.loads(path.read_text())
    profiles = payload.get("profiles", {})
    return {
        profile_id: CityFeatureSet(profile_id=profile_id, **profile)
        for profile_id, profile in profiles.items()
    }


def load_city_signature_input(city_profile: str) -> CitySignatureInput:
    """Load one named test fixture signature input profile."""
    city_profile = DEPRECATED_PROFILE_ALIASES.get(city_profile, city_profile)
    profiles = load_city_feature_sets()
    try:
        feature_set = profiles[city_profile]
    except KeyError as exc:
        available = ", ".join(sorted(profiles))
        raise ValueError(
            f"Unknown city profile '{city_profile}'. Available profiles: {available}"
        ) from exc
    return CitySignatureInput(city_profile=city_profile, feature_set=feature_set)


def _factor_weights(weights: Mapping[str, Any], vector: str) -> dict[str, float]:
    configured = weights.get("factor_weights_by_vector", {}).get(vector, {})
    return {factor: float(configured.get(factor, 1.0)) for factor in VANGUARD_FACTORS}


def _feature_index(feature_set: CityFeatureSet) -> dict[tuple[str, str], list[float]]:
    index: dict[tuple[str, str], list[float]] = {}
    for feature in feature_set.features:
        index.setdefault((feature.vector, feature.factor), []).append(feature.value)
    return index


def _weighted_average(scores: Mapping[str, VanguardFactorScore]) -> float:
    weighted_total = sum(score.score * score.weight for score in scores.values())
    weight_total = sum(score.weight for score in scores.values())
    if weight_total == 0:
        return 0.0
    return _bounded_score(weighted_total / weight_total)


def _primary_vector_score(
    vector: str,
    feature_set: CityFeatureSet,
    index: Mapping[tuple[str, str], list[float]],
    weights: Mapping[str, Any],
) -> VectorSignatureScore:
    factors: dict[str, VanguardFactorScore] = {}
    vector_weights = _factor_weights(weights, vector)
    for factor in VANGUARD_FACTORS:
        values = index.get((vector, factor), [])
        score = _bounded_score((sum(values) / len(values)) * 100) if values else 0.0
        weight = vector_weights[factor] if values else 0.0
        factors[factor] = VanguardFactorScore(
            factor=factor,
            score=score,
            weight=weight,
            feature_count=len(values),
            source_status=feature_set.source_type,
        )
    raw_score = _weighted_average(factors)
    return VectorSignatureScore(
        vector=vector,
        score=raw_score,
        raw_observed_score=raw_score,
        coverage_adjusted_score=raw_score,
        final_score=raw_score,
        dampening_factor=1.0,
        dampening_reason="No coverage dampening applied in fixture-weighted scoring.",
        factors=factors,
        factor_breakdown=factors,
        drivers=vector_drivers(vector, [feature.model_dump() for feature in feature_set.features]),
    )


def _radr_factor_score(
    factor: str,
    index: Mapping[tuple[str, str], list[float]],
    primary_vectors: Mapping[str, VectorSignatureScore],
    explicit_weight: float,
) -> tuple[float, int, bool]:
    primary_scores = [
        primary_vectors[vector].factors[factor].score
        for vector in PRIMARY_VECTORS
        if primary_vectors[vector].factors[factor].feature_count > 0
    ]
    if not primary_scores:
        return 0.0, len(index.get(("radr_fusion", factor), [])), False
    overlap_component = sum(primary_scores) / len(primary_scores)
    explicit_values = index.get(("radr_fusion", factor), [])
    explicit_component = (
        _bounded_score((sum(explicit_values) / len(explicit_values)) * 100)
        if explicit_values
        else overlap_component
    )
    overlap_weight = 1.0 - explicit_weight
    score = overlap_component * overlap_weight + explicit_component * explicit_weight
    return _bounded_score(score), len(explicit_values), True


def _radr_vector_score(
    feature_set: CityFeatureSet,
    index: Mapping[tuple[str, str], list[float]],
    primary_vectors: Mapping[str, VectorSignatureScore],
    weights: Mapping[str, Any],
) -> VectorSignatureScore:
    factors: dict[str, VanguardFactorScore] = {}
    vector_weights = _factor_weights(weights, "radr_fusion")
    explicit_weight = float(
        weights.get("radr_fusion_rule", {}).get("explicit_indicator_weight", 0.35)
    )
    for factor in VANGUARD_FACTORS:
        score, feature_count, has_overlap = _radr_factor_score(
            factor,
            index,
            primary_vectors,
            explicit_weight,
        )
        factors[factor] = VanguardFactorScore(
            factor=factor,
            score=score,
            weight=vector_weights[factor] if has_overlap or feature_count > 0 else 0.0,
            feature_count=feature_count,
            source_status=feature_set.source_type,
        )
    raw_score = _weighted_average(factors)
    return VectorSignatureScore(
        vector="radr_fusion",
        score=raw_score,
        raw_observed_score=raw_score,
        coverage_adjusted_score=raw_score,
        final_score=raw_score,
        dampening_factor=1.0,
        dampening_reason="No coverage dampening applied in fixture-weighted scoring.",
        factors=factors,
        factor_breakdown=factors,
        drivers=vector_drivers(
            "radr_fusion",
            [feature.model_dump() for feature in feature_set.features],
        ),
    )


def score_city_signature(city_profile: str) -> CitySignatureResult:
    """Score a named test fixture profile with transparent weighted factors."""
    city_input = load_city_signature_input(city_profile)
    city_profile = city_input.city_profile
    return score_city_feature_set(
        feature_set=city_input.feature_set,
        input_profile=city_profile,
        data_status="test_fixture_only",
        not_for_model_validation=city_input.feature_set.fixture_only,
    )


def score_city_feature_set(
    feature_set: CityFeatureSet,
    input_profile: str,
    data_status: str,
    not_for_model_validation: bool,
) -> CitySignatureResult:
    """Score an already-validated city feature set."""
    weights = _load_weights()
    index = _feature_index(feature_set)
    vectors: dict[str, VectorSignatureScore] = {}

    for vector in PRIMARY_VECTORS:
        vectors[vector] = _primary_vector_score(vector, feature_set, index, weights)
    vectors["radr_fusion"] = _radr_vector_score(feature_set, index, vectors, weights)

    data_gaps = data_gaps_for_features(feature.model_dump() for feature in feature_set.features)
    confidence = confidence_for_city_baseline(
        feature_set=feature_set,
        expected_feature_slots=len(UTS_VECTORS) * len(VANGUARD_FACTORS),
        data_gaps=data_gaps,
    )
    return CitySignatureResult(
        city_profile=input_profile,
        display_name=feature_set.display_name,
        data_status=data_status,
        not_for_model_validation=not_for_model_validation,
        vectors=vectors,
        confidence=confidence,
        data_gaps=data_gaps,
        top_drivers=top_factor_drivers(vectors),
        model_run=ModelRunMetadata(
            model_version=str(weights.get("model_version", "0.1.0")),
            timestamp=datetime.now(UTC).isoformat(),
            input_profile=input_profile,
            scoring_method=str(
                weights.get(
                    "scoring_method",
                    "weighted vector-factor scoring with transparent RADR overlap rule",
                )
            ),
        ),
    )


def score_signature(
    location: str,
    radius_m: int | None = None,
    features: Iterable[Mapping[str, object]] | None = None,
) -> SignatureScore:
    """Return a transparent placeholder signature with vector-by-factor scores."""
    feature_list = list(features or [])
    vectors: dict[str, VectorScore] = {}

    for vector_index, vector in enumerate(UTS_VECTORS, start=1):
        factors: dict[str, float] = {}
        for factor_index, factor in enumerate(VANGUARD_FACTORS, start=1):
            matching = [
                item
                for item in feature_list
                if item.get("vector") == vector and item.get("factor") == factor
            ]
            if matching:
                raw = sum(float(item.get("value", 0.0)) for item in matching) / len(matching)
                factor_score = _bounded_score(raw * 100)
            else:
                factor_score = _bounded_score(20 + vector_index * 3 + factor_index)
            factors[factor] = factor_score
        vector_score = _bounded_score(sum(factors.values()) / len(factors))
        vectors[vector] = VectorScore(vector=vector, score=vector_score, factors=factors)

    return SignatureScore(
        location=location,
        radius_m=radius_m,
        vectors=vectors,
        confidence=confidence_from_feature_count(len(feature_list)),
    )
