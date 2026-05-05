"""Confidence labels for transparent public-safe scoring."""

from __future__ import annotations

from uts_signature.schemas import CityFeatureSet, DataGap

CONFIDENCE_LABELS: tuple[str, ...] = (
    "low",
    "low-medium",
    "medium",
    "medium-high",
    "high",
)


def confidence_from_feature_count(feature_count: int) -> str:
    """Return a coarse confidence label based on available feature count."""
    if feature_count <= 0:
        return "low"
    if feature_count == 1:
        return "low-medium"
    if feature_count <= 3:
        return "medium"
    if feature_count <= 5:
        return "medium-high"
    return "high"


def confidence_for_city_baseline(
    feature_set: CityFeatureSet,
    expected_feature_slots: int,
    data_gaps: list[DataGap],
) -> str:
    """Assess confidence from completeness, source status, coverage, and transparency.

    Phase 01 fixtures are test-only. They are useful for deterministic unit tests,
    but they must not be treated as model validation or real-world estimates.
    """
    if expected_feature_slots <= 0:
        return "low"

    completeness = len(feature_set.features) / expected_feature_slots
    gap_penalty = min(0.35, len(data_gaps) * 0.015)
    synthetic_penalty = 0.2 if feature_set.source_type == "synthetic" else 0.0
    fixture_penalty = 0.35 if feature_set.fixture_only else 0.0
    transparency_bonus = 0.1
    confidence_score = max(
        0.0,
        min(
            1.0,
            completeness - gap_penalty - synthetic_penalty - fixture_penalty + transparency_bonus,
        ),
    )

    if confidence_score < 0.25:
        label = "low"
    elif confidence_score < 0.45:
        label = "low-medium"
    elif confidence_score < 0.68:
        label = "medium"
    elif confidence_score < 0.86:
        label = "medium-high"
    else:
        label = "high"

    if feature_set.fixture_only:
        return "low-medium" if label not in {"low", "low-medium"} else label
    if feature_set.source_type == "synthetic" and label in {"medium", "medium-high", "high"}:
        return "low-medium"
    return label
