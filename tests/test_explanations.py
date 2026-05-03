from uts_signature.explanations import top_drivers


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
