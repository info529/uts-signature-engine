"""Public-safe explanation driver helpers."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from uts_signature.schemas import DataGap, ExplanationDriver, VectorSignatureScore
from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS


def top_drivers(
    features: Iterable[Mapping[str, object]],
    limit: int = 3,
) -> list[dict[str, object]]:
    """Return simple public-safe drivers from supplied feature indicators."""
    drivers = []
    for feature in features:
        vector = str(feature.get("vector", "unknown"))
        factor = str(feature.get("factor", "unknown"))
        name = str(feature.get("name", "synthetic feature"))
        value = float(feature.get("value", 0.0))
        drivers.append(
            {
                "vector": vector,
                "factor": factor,
                "driver": name,
                "value": value,
                "summary": f"{name} contributes to {vector} through {factor}.",
            }
        )
    drivers.sort(key=lambda item: float(item["value"]), reverse=True)
    return drivers[:limit]


def vector_drivers(
    vector: str,
    features: Iterable[Mapping[str, object]],
    limit: int = 3,
) -> list[ExplanationDriver]:
    """Return top exposure drivers for one vector without operational guidance."""
    drivers: list[ExplanationDriver] = []
    for feature in features:
        if feature.get("vector") != vector:
            continue
        score = max(0.0, min(100.0, float(feature.get("value", 0.0)) * 100))
        factor = str(feature.get("factor", "unknown"))
        name = str(feature.get("name", "synthetic feature"))
        summary = str(feature.get("summary", "Synthetic public-safe indicator."))
        drivers.append(
            ExplanationDriver(
                vector=vector,
                factor=factor,
                driver=name,
                score=score,
                summary=(
                    f"{summary} This explains exposure contribution and uncertainty only."
                ),
            )
        )
    drivers.sort(key=lambda item: item.score, reverse=True)
    return drivers[:limit]


def top_factor_drivers(
    vectors: Mapping[str, VectorSignatureScore],
    limit: int = 5,
) -> list[ExplanationDriver]:
    """Return top VANGUARD factor drivers across all vectors."""
    drivers: list[ExplanationDriver] = []
    for vector_score in vectors.values():
        for factor_score in vector_score.factors.values():
            drivers.append(
                ExplanationDriver(
                    vector=vector_score.vector,
                    factor=factor_score.factor,
                    driver=f"{factor_score.factor} factor score",
                    score=factor_score.score,
                    summary=(
                        f"{vector_score.vector} is influenced by the "
                        f"{factor_score.factor} factor at {factor_score.score:.1f}/100, "
                        "with uncertainty reflected in the data gaps."
                    ),
                )
            )
    drivers.sort(key=lambda item: item.score, reverse=True)
    return drivers[:limit]


def data_gaps_for_features(features: Iterable[Mapping[str, object]]) -> list[DataGap]:
    """Identify missing vector-by-factor indicators."""
    present = {
        (str(feature.get("vector")), str(feature.get("factor")))
        for feature in features
        if feature.get("vector") and feature.get("factor")
    }
    gaps: list[DataGap] = []
    for vector in UTS_VECTORS:
        for factor in VANGUARD_FACTORS:
            if (vector, factor) not in present:
                gaps.append(
                    DataGap(
                        vector=vector,
                        factor=factor,
                        gap="No explicit indicator provided for this vector-factor slot.",
                        impact=(
                            "No feature value is asserted for this slot; the weighted "
                            "score omits this slot rather than treating it as evidence."
                        ),
                    )
                )
    if not gaps:
        gaps.append(
            DataGap(
                vector="all_vectors",
                factor="all_factors",
                gap=(
                    "No live or independently verified city data is ingested in this run."
                ),
                impact=(
                    "Confidence is capped by source coverage, provenance, and data gaps."
                ),
            )
        )
    return gaps
