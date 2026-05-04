import pytest

from uts_signature.scoring import load_city_feature_sets, score_city_signature, score_signature
from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS


def test_scoring_returns_all_vectors_with_bounded_scores() -> None:
    result = score_signature(location="Washington, DC", radius_m=1000)

    assert tuple(result.vectors) == UTS_VECTORS
    for vector_score in result.vectors.values():
        assert 0 <= vector_score.score <= 100


def test_each_vector_contains_vanguard_factor_breakdown() -> None:
    result = score_signature(location="Washington, DC", radius_m=1000)

    for vector_score in result.vectors.values():
        assert tuple(vector_score.factors) == VANGUARD_FACTORS
        for factor_score in vector_score.factors.values():
            assert 0 <= factor_score <= 100


def test_city_scoring_returns_all_vectors_and_factors() -> None:
    result = score_city_signature("baseline_metro")

    assert tuple(result.vectors) == UTS_VECTORS
    for vector_score in result.vectors.values():
        assert tuple(vector_score.factors) == VANGUARD_FACTORS
        assert 0 <= vector_score.score <= 100
        for factor_score in vector_score.factors.values():
            assert 0 <= factor_score.score <= 100


def test_city_weighted_score_is_deterministic() -> None:
    result = score_city_signature("baseline_metro")
    visual = result.vectors["visual_physical"]
    expected = (
        56 * 1.30
        + 48 * 0.90
        + 52 * 1.00
        + 57 * 1.15
        + 35 * 0.90
        + 40 * 0.75
        + 42 * 0.85
        + 46 * 1.10
    ) / (1.30 + 0.90 + 1.00 + 1.15 + 0.90 + 0.75 + 0.85 + 1.10)

    assert visual.score == pytest.approx(expected)


def test_radr_fusion_uses_transparent_cross_vector_overlap() -> None:
    result = score_city_signature("baseline_metro")

    no_explicit_visibility_overlap = (56 + 50 + 40 + 47 + 46) / 5
    assert result.vectors["radr_fusion"].factors["visibility"].score == pytest.approx(
        no_explicit_visibility_overlap
    )

    architecture_overlap = (40 + 47 + 49 + 44 + 52) / 5
    expected_architecture = architecture_overlap * 0.65 + 45 * 0.35
    assert (
        result.vectors["radr_fusion"].factors["architecture_fusion_maturity"].score
        == pytest.approx(expected_architecture)
    )


def test_synthetic_city_profiles_load_correctly() -> None:
    profiles = load_city_feature_sets()

    assert sorted(profiles) == [
        "baseline_metro",
        "commercial_border_city",
        "transit_hub_city",
    ]
    for profile in profiles.values():
        assert profile.source_type == "synthetic"
        assert profile.features


def test_city_explanations_include_drivers_and_data_gaps() -> None:
    result = score_city_signature("baseline_metro")

    assert result.top_drivers
    assert result.data_gaps
