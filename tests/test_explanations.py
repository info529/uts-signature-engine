from uts_signature.explanations import data_gaps_for_features, top_drivers


def test_explanations_return_driver_when_features_exist() -> None:
    drivers = top_drivers(
        [
            {
                "name": "synthetic venue density",
                "vector": "visual_physical",
                "factor": "visibility",
                "value": 0.7,
            }
        ]
    )

    assert drivers
    assert drivers[0]["vector"] == "visual_physical"
    assert drivers[0]["factor"] == "visibility"


def test_data_gap_generation_is_public_safe() -> None:
    gaps = data_gaps_for_features(
        [
            {
                "name": "synthetic venue density",
                "vector": "visual_physical",
                "factor": "visibility",
                "value": 0.7,
            }
        ]
    )

    assert gaps
    assert "No explicit synthetic indicator" in gaps[0].gap
