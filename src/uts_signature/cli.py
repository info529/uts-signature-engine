"""Command-line interface for UTS scoring."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from uts_signature.scoring import DEPRECATED_PROFILE_ALIASES, score_city_signature, score_signature

app = typer.Typer(help="UTS Signature Engine CLI.")


@app.callback()
def main() -> None:
    """UTS Signature Engine command group."""


@app.command()
def score(location: str = typer.Option(...), radius_m: int = typer.Option(1000)) -> None:
    """Score a location with placeholder synthetic defaults."""
    result = score_signature(location=location, radius_m=radius_m)
    typer.echo(json.dumps(result.model_dump(), indent=2))


@app.command("city-score")
def city_score(
    fixture_profile: Annotated[
        str | None,
        typer.Option("--fixture-profile", help="Test-only fixture profile id."),
    ] = None,
    city_profile: Annotated[
        str | None,
        typer.Option(
            "--city-profile",
            help="Deprecated test-fixture alias; use --fixture-profile.",
        ),
    ] = None,
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
    output: Annotated[Path | None, typer.Option(help="Optional JSON output path.")] = None,
) -> None:
    """Score a test-only fixture profile; this is not a real city score."""
    selected_profile = fixture_profile or city_profile
    if selected_profile is None:
        raise typer.BadParameter("Provide --fixture-profile.")
    if city_profile is not None and fixture_profile is None:
        selected_profile = DEPRECATED_PROFILE_ALIASES.get(city_profile, city_profile)
    result = score_city_signature(city_profile=selected_profile)
    json_text = json.dumps(result.model_dump(), indent=2 if pretty else None)
    if output is not None:
        target = output
        if not target.is_absolute() and target.parent == Path("."):
            target = Path("outputs/signatures") / target
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json_text + "\n")
    typer.echo(json_text)


if __name__ == "__main__":
    app()
