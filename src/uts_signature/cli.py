"""Command-line interface for placeholder UTS scoring."""

from __future__ import annotations

import json

import typer

from uts_signature.scoring import score_signature

app = typer.Typer(help="UTS Signature Engine placeholder CLI.")


@app.callback()
def main() -> None:
    """UTS Signature Engine command group."""


@app.command()
def score(location: str = typer.Option(...), radius_m: int = typer.Option(1000)) -> None:
    """Score a location with placeholder synthetic defaults."""
    result = score_signature(location=location, radius_m=radius_m)
    typer.echo(json.dumps(result.model_dump(), indent=2))


if __name__ == "__main__":
    app()
