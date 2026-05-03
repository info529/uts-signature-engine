from uts_signature.confidence import CONFIDENCE_LABELS, confidence_from_feature_count
from uts_signature.scoring import score_signature


def test_confidence_labels_are_restricted() -> None:
    assert CONFIDENCE_LABELS == ("low", "low-medium", "medium", "medium-high", "high")
    assert confidence_from_feature_count(0) in CONFIDENCE_LABELS
    assert score_signature("Washington, DC").confidence in CONFIDENCE_LABELS
