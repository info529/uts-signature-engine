import json

from typer.testing import CliRunner

from uts_signature.cli import app


def test_city_score_cli_outputs_json_for_synthetic_profile() -> None:
    runner = CliRunner()

    result = runner.invoke(app, ["city-score", "--city-profile", "baseline_metro"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["city_profile"] == "baseline_metro"
    assert "radr_fusion" in payload["vectors"]
