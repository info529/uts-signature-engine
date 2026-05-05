from uts_signature.confidence import CONFIDENCE_LABELS, confidence_from_feature_count
from uts_signature.scoring import score_city_signature, score_signature


def test_confidence_labels_are_restricted() -> None:
    assert CONFIDENCE_LABELS == ("low", "low-medium", "medium", "medium-high", "high")
    assert confidence_from_feature_count(0) in CONFIDENCE_LABELS
    assert score_signature("Washington, DC").confidence in CONFIDENCE_LABELS
    assert score_city_signature("test_fixture_baseline").confidence in CONFIDENCE_LABELS


def test_fixture_confidence_is_capped_at_low_medium() -> None:
    assert score_city_signature("test_fixture_transit_hub").confidence in {"low", "low-medium"}
