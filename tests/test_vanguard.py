from uts_signature.vanguard import VANGUARD_FACTORS


def test_all_eight_vanguard_factors_are_defined() -> None:
    assert VANGUARD_FACTORS == (
        "visibility",
        "activity_pattern",
        "networks_infrastructure",
        "geospatial_context",
        "user_identity_data",
        "architecture_fusion_maturity",
        "retention_resolution",
        "devices_artifacts",
    )
