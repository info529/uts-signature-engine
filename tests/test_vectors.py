from uts_signature.vectors import UTS_VECTORS


def test_all_six_uts_vectors_are_defined() -> None:
    assert UTS_VECTORS == (
        "visual_physical",
        "electronic_signals",
        "cyber_financial",
        "travel",
        "online_activity_services",
        "radr_fusion",
    )
