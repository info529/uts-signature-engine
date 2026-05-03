"""Placeholder bounded scoring for phase 00."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from uts_signature.confidence import confidence_from_feature_count
from uts_signature.schemas import SignatureScore, VectorScore
from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS


def _bounded_score(value: float) -> float:
    return max(0.0, min(100.0, float(value)))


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
