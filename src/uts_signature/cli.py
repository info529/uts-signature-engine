"""Command-line interface for UTS scoring."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from uts_signature.scoring import score_city_signature, score_signature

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
    city_profile: Annotated[str, typer.Option(help="Synthetic city profile id.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
    output: Annotated[Path | None, typer.Option(help="Optional JSON output path.")] = None,
) -> None:
    """Score a synthetic/public-safe Phase 01 city baseline profile."""
    result = score_city_signature(city_profile=city_profile)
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
