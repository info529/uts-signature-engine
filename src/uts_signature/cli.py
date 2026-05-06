"""Command-line interface for UTS scoring."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from uts_signature.cell_scoring import H3CellScoringError, h3_cell_score_payload
from uts_signature.h3_grid import H3GridError
from uts_signature.point_radius import PointRadiusError, point_radius_payload
from uts_signature.public_city_signature import (
    extract_public_sample_features,
    inspect_public_sample_layout,
    score_public_sample,
)
from uts_signature.route_scoring import RouteScoringError, route_score_payload
from uts_signature.scoring import DEPRECATED_PROFILE_ALIASES, score_city_signature, score_signature
from uts_signature.sources.checksums import compute_raw_file_checksums
from uts_signature.sources.city_open_data_adapter import CityOpenDataValidationError
from uts_signature.sources.composition import compose_public_sample
from uts_signature.sources.gtfs_adapter import GTFSValidationError, is_gtfs_path, validate_gtfs_feed
from uts_signature.sources.import_workflow import build_import_report, prepare_sample_directory
from uts_signature.sources.manifest import ManifestValidationError, load_manifest, manifest_metadata
from uts_signature.sources.public_sample_loader import load_public_sample
from uts_signature.spatial_indexing import spatially_index_public_sample

app = typer.Typer(help="UTS Signature Engine CLI.")
sources_app = typer.Typer(help="Public source manifest tools.")
public_sample_app = typer.Typer(help="Local public-sample tools.")
app.add_typer(sources_app, name="sources")
app.add_typer(public_sample_app, name="public-sample")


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


@sources_app.command("validate-manifest")
def validate_manifest(
    path: Annotated[Path, typer.Option(help="Path to source_manifest.yaml.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Validate a local public-source manifest without live source access."""
    try:
        manifest = load_manifest(path)
    except ManifestValidationError as exc:
        raise typer.BadParameter(str(exc)) from exc
    payload = {
        "valid": True,
        "path": path.as_posix(),
        "source_manifest": manifest_metadata(manifest),
        "not_live_fetched": True,
    }
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@sources_app.command("init-sample")
def init_sample(
    sample_id: Annotated[str, typer.Option(help="New local public sample directory id.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Create a public geospatial sample directory skeleton without fetching data."""
    try:
        sample_path = prepare_sample_directory(sample_id)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc
    payload = {
        "created_or_ready": True,
        "sample_path": sample_path.as_posix(),
        "raw_dir": (sample_path / "raw").as_posix(),
        "processed_dir": (sample_path / "processed").as_posix(),
        "manifest_path": (sample_path / "source_manifest.yaml").as_posix(),
        "not_live_fetched": True,
    }
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@sources_app.command("import-report")
def import_report(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Report import readiness, manifest status, raw files, and checksums."""
    payload = build_import_report(sample_path).as_dict()
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@sources_app.command("checksum")
def checksum(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Compute checksums for declared raw files without modifying raw data."""
    report = build_import_report(sample_path)
    raw_files = [sample_path / raw_file for raw_file in report.present_declared_raw_files]
    payload = {
        "sample_path": sample_path.as_posix(),
        "raw_file_checksums": compute_raw_file_checksums(sample_path, raw_files),
        "manifest_valid": report.manifest_valid,
        "manifest_errors": list(report.manifest_errors),
        "not_live_fetched": True,
    }
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@sources_app.command("validate-gtfs")
def validate_gtfs(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Validate local GTFS static feed files declared by a public sample manifest."""
    try:
        sample = load_public_sample(sample_path)
        gtfs_files = [path for path in sample.raw_files if is_gtfs_path(path)]
        payload = {
            "sample_path": sample_path.as_posix(),
            "gtfs_feeds": [
                validate_gtfs_feed(path, source_id=sample.manifest.source_id)
                for path in gtfs_files
            ],
            "gtfs_source_family_detected": bool(gtfs_files),
            "not_live_fetched": True,
        }
    except (ManifestValidationError, GTFSValidationError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@sources_app.command("validate-city-open-data")
def validate_city_open_data(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Validate local city open data files declared by public sample manifests."""
    try:
        composed = compose_public_sample(sample_path)
        summaries = [
            summary
            for source in composed.sources
            for summary in source.city_open_data_summaries
        ]
        payload = {
            "sample_path": sample_path.as_posix(),
            "city_open_data": [
                {
                    "valid": True,
                    "source_files": list(summary.source_files),
                    "source_family": summary.source_family,
                    "source_type": summary.source_type,
                    "dataset_type": summary.dataset_type,
                    "record_count": summary.record_count,
                    "warnings": list(summary.warnings),
                    "not_live_fetched": True,
                }
                for summary in summaries
            ],
            "city_open_data_source_family_detected": bool(summaries),
            "not_live_fetched": True,
        }
    except (
        ManifestValidationError,
        CityOpenDataValidationError,
        ValueError,
    ) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@public_sample_app.command("extract-features")
def public_sample_extract_features(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    include_spatial_index: Annotated[
        bool,
        typer.Option(
            "--include-spatial-index",
            help="Include H3 spatial indexing metadata for coordinate-bearing observations.",
        ),
    ] = False,
    h3_resolution: Annotated[
        int,
        typer.Option(help="H3 resolution used when --include-spatial-index is set."),
    ] = 9,
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Extract features from a local public sample without network access."""
    try:
        payload = extract_public_sample_features(sample_path)
        if include_spatial_index:
            spatial = spatially_index_public_sample(
                sample_path,
                h3_resolution=h3_resolution,
            )
            payload["spatial_indexing"] = {
                "run_metadata": spatial.run_metadata.model_dump(),
                "cell_summaries": [
                    summary.model_dump() for summary in spatial.cell_summaries
                ],
                "limitations": spatial.limitations,
            }
    except (ManifestValidationError, H3GridError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@public_sample_app.command("inspect")
def public_sample_inspect(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Inspect a single-source or multi-source public sample without network access."""
    try:
        payload = inspect_public_sample_layout(sample_path)
    except (ManifestValidationError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@public_sample_app.command("score")
def public_sample_score(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    include_spatial_summary: Annotated[
        bool,
        typer.Option(
            "--include-spatial-summary",
            help="Include H3 spatial coverage summary without cell-level UTS scores.",
        ),
    ] = False,
    h3_resolution: Annotated[
        int,
        typer.Option(help="H3 resolution used when --include-spatial-summary is set."),
    ] = 9,
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Score a local public sample without live fetching."""
    try:
        payload = score_public_sample(sample_path)
        if include_spatial_summary:
            spatial = spatially_index_public_sample(
                sample_path,
                h3_resolution=h3_resolution,
            )
            payload["spatial_coverage_summary"] = {
                "h3_resolution": spatial.h3_resolution,
                "indexed_observation_count": (
                    spatial.run_metadata.indexed_observation_count
                ),
                "non_spatial_observation_count": (
                    spatial.run_metadata.non_spatial_observation_count
                ),
                "h3_cell_count": spatial.run_metadata.h3_cell_count,
                "source_families_present": spatial.source_families_present,
                "limitations": spatial.limitations,
                "cell_level_uts_scoring": "deferred",
            }
    except (ManifestValidationError, H3GridError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@public_sample_app.command("spatial-index")
def public_sample_spatial_index(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    h3_resolution: Annotated[int, typer.Option(help="H3 resolution for cell assignment.")] = 9,
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Assign coordinate-bearing public-sample observations to H3 cells."""
    try:
        result = spatially_index_public_sample(
            sample_path,
            h3_resolution=h3_resolution,
        )
    except (ManifestValidationError, H3GridError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(result.model_dump(), indent=2 if pretty else None))


@public_sample_app.command("cell-score")
def public_sample_cell_score(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    h3_resolution: Annotated[int, typer.Option(help="H3 resolution for cell assignment.")] = 9,
    h3_cell: Annotated[
        str | None,
        typer.Option(help="Optional selected H3 cell id to score."),
    ] = None,
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Score file-backed public-sample observations grouped by H3 cell."""
    try:
        payload = h3_cell_score_payload(
            sample_path,
            h3_resolution=h3_resolution,
            h3_cell=h3_cell,
        )
    except (
        ManifestValidationError,
        H3GridError,
        H3CellScoringError,
        ValueError,
    ) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@public_sample_app.command("point-radius")
def public_sample_point_radius(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    lat: Annotated[float, typer.Option(help="Query latitude.")],
    lon: Annotated[float, typer.Option(help="Query longitude.")],
    radius_m: Annotated[float, typer.Option(help="Query radius in meters.")],
    h3_resolution: Annotated[int, typer.Option(help="H3 resolution for spatial indexing.")] = 9,
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Score file-backed public-sample observations within a point-radius query."""
    try:
        payload = point_radius_payload(
            sample_path,
            query_lat=lat,
            query_lon=lon,
            radius_m=radius_m,
            h3_resolution=h3_resolution,
        )
    except (ManifestValidationError, H3GridError, PointRadiusError, ValueError) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


@public_sample_app.command("route-score")
def public_sample_route_score(
    sample_path: Annotated[Path, typer.Option(help="Path to local public sample directory.")],
    route_file: Annotated[Path, typer.Option(help="Path to route JSON file.")],
    h3_resolution: Annotated[int, typer.Option(help="H3 resolution for route scoring.")] = 9,
    buffer_radius_m: Annotated[
        float,
        typer.Option(help="Buffer radius around route segments in meters."),
    ] = 75,
    pretty: Annotated[bool, typer.Option(help="Pretty-print JSON output.")] = False,
) -> None:
    """Score file-backed public-sample observations along an ordered route."""
    try:
        payload = route_score_payload(
            sample_path,
            route_file=route_file,
            h3_resolution=h3_resolution,
            buffer_radius_m=buffer_radius_m,
        )
    except (
        ManifestValidationError,
        H3GridError,
        RouteScoringError,
        ValueError,
    ) as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(json.dumps(payload, indent=2 if pretty else None))


if __name__ == "__main__":
    app()
