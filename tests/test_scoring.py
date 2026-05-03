from uts_signature.scoring import score_signature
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
