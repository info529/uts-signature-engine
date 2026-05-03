"""Confidence labels for placeholder scoring."""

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
