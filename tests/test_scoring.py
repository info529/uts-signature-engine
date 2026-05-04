import json
from pathlib import Path

import pytest

from uts_signature.scoring import load_city_feature_sets, score_city_signature, score_signature
from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[1]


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
    result = score_city_signature("test_fixture_baseline")

    assert tuple(result.vectors) == UTS_VECTORS
    for vector_score in result.vectors.values():
        assert tuple(vector_score.factors) == VANGUARD_FACTORS
        assert 0 <= vector_score.score <= 100
        for factor_score in vector_score.factors.values():
            assert 0 <= factor_score.score <= 100


def test_city_weighted_score_is_deterministic() -> None:
    result = score_city_signature("test_fixture_baseline")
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
    result = score_city_signature("test_fixture_baseline")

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


def test_fixture_profiles_load_with_quarantine_flags() -> None:
    profiles = load_city_feature_sets()

    assert sorted(profiles) == [
        "test_fixture_baseline",
        "test_fixture_commercial_crossing",
        "test_fixture_transit_hub",
    ]
    for profile in profiles.values():
        assert profile.source_type == "synthetic_test_fixture"
        assert profile.fixture_only is True
        assert profile.not_representative is True
        assert profile.features


def test_fixture_file_is_explicitly_marked_test_only() -> None:
    fixture_path = ROOT / "data/samples/test_fixtures/city_feature_fixtures.json"
    payload = json.loads(fixture_path.read_text())

    assert payload["fixture_only"] is True
    assert payload["not_representative"] is True
    assert payload["source_type"] == "synthetic_test_fixture"
    for profile in payload["profiles"].values():
        assert profile["fixture_only"] is True
        assert profile["not_representative"] is True
        assert profile["source_type"] == "synthetic_test_fixture"


def test_city_explanations_include_drivers_and_data_gaps() -> None:
    result = score_city_signature("test_fixture_baseline")

    assert result.top_drivers
    assert result.data_gaps


def test_fixture_outputs_are_marked_not_for_model_validation() -> None:
    result = score_city_signature("test_fixture_baseline")

    assert result.data_status == "test_fixture_only"
    assert result.not_for_model_validation is True
