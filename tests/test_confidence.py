from uts_signature.confidence import CONFIDENCE_LABELS, confidence_from_feature_count
from uts_signature.scoring import score_city_signature, score_signature


def test_confidence_labels_are_restricted() -> None:
    assert CONFIDENCE_LABELS == ("low", "low-medium", "medium", "medium-high", "high")
    assert confidence_from_feature_count(0) in CONFIDENCE_LABELS
    assert score_signature("Washington, DC").confidence in CONFIDENCE_LABELS
    assert score_city_signature("baseline_metro").confidence in CONFIDENCE_LABELS


def test_synthetic_city_confidence_is_not_high() -> None:
    assert score_city_signature("transit_hub_city").confidence != "high"
