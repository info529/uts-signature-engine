import json

from typer.testing import CliRunner

from uts_signature.cli import app


def test_city_score_cli_outputs_json_for_fixture_profile() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["city-score", "--fixture-profile", "test_fixture_baseline"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["city_profile"] == "test_fixture_baseline"
    assert payload["data_status"] == "test_fixture_only"
    assert payload["not_for_model_validation"] is True
    assert "radr_fusion" in payload["vectors"]
