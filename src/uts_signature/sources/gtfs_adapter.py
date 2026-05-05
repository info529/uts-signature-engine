"""File-backed GTFS static feed adapter with no network access."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

REQUIRED_GTFS_FILES: tuple[str, ...] = (
    "stops.txt",
    "routes.txt",
    "trips.txt",
    "stop_times.txt",
)
OPTIONAL_GTFS_FILES: tuple[str, ...] = (
    "calendar.txt",
    "calendar_dates.txt",
    "agency.txt",
)


class GTFSValidationError(ValueError):
    """Raised when a local GTFS static feed fails validation."""


@dataclass(frozen=True)
class GTFSFeatureObservation:
    feature_name: str
    value: float
    units: str
    source_provenance: str
    coverage_notes: str


@dataclass(frozen=True)
class GTFSFeedSummary:
    source_path: str
    source_family: str
    source_type: str
    required_files_present: tuple[str, ...]
    optional_files_present: tuple[str, ...]
    stop_count: int
    route_count: int
    trip_count: int
    service_days_present: bool
    transfer_proxy_count: int
    feature_observations: tuple[GTFSFeatureObservation, ...]


def is_gtfs_path(path: Path) -> bool:
    """Return whether a local path looks like a GTFS static feed input."""
    if path.is_dir():
        return any((path / name).exists() for name in REQUIRED_GTFS_FILES)
    if path.suffix.lower() == ".zip":
        try:
            with ZipFile(path) as archive:
                names = {Path(name).name for name in archive.namelist()}
            return bool(set(REQUIRED_GTFS_FILES) & names)
        except Exception:
            return False
    return False


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _validate_required_files(feed_path: Path) -> None:
    missing = [name for name in REQUIRED_GTFS_FILES if not (feed_path / name).exists()]
    if missing:
        raise GTFSValidationError(
            "GTFS feed missing required file(s): " + ", ".join(sorted(missing))
        )


def _transfer_proxy_count(stops: list[dict[str, str]]) -> int:
    parent_counts: dict[str, int] = {}
    name_counts: dict[str, int] = {}
    for stop in stops:
        parent = (stop.get("parent_station") or "").strip()
        name = (stop.get("stop_name") or "").strip().casefold()
        if parent:
            parent_counts[parent] = parent_counts.get(parent, 0) + 1
        elif name:
            name_counts[name] = name_counts.get(name, 0) + 1
    grouped = sum(count for count in parent_counts.values() if count > 1)
    repeated_names = sum(count for count in name_counts.values() if count > 1)
    return grouped + repeated_names


def _normalized_count(count: int, scale: int) -> float:
    if count <= 0:
        return 0.0
    return min(1.0, count / scale)


def _summarize_feed(feed_path: Path, source_path: str, source_id: str) -> GTFSFeedSummary:
    _validate_required_files(feed_path)
    stops = _read_csv(feed_path / "stops.txt")
    routes = _read_csv(feed_path / "routes.txt")
    trips = _read_csv(feed_path / "trips.txt")
    stop_times = _read_csv(feed_path / "stop_times.txt")
    required_present = tuple(name for name in REQUIRED_GTFS_FILES if (feed_path / name).exists())
    optional_present = tuple(name for name in OPTIONAL_GTFS_FILES if (feed_path / name).exists())
    service_days_present = any(
        (feed_path / name).exists() for name in ("calendar.txt", "calendar_dates.txt")
    )
    transfer_count = _transfer_proxy_count(stops)
    stop_count = len(stops)
    route_count = len(routes)
    trip_count = len(trips)
    stop_time_count = len(stop_times)
    observations = (
        GTFSFeatureObservation(
            feature_name="gtfs_stop_count",
            value=_normalized_count(stop_count, 50),
            units="normalized_static_feed_count",
            source_provenance=source_id,
            coverage_notes=f"Derived from {stop_count} GTFS stop record(s).",
        ),
        GTFSFeatureObservation(
            feature_name="gtfs_route_count",
            value=_normalized_count(route_count, 20),
            units="normalized_static_feed_count",
            source_provenance=source_id,
            coverage_notes=f"Derived from {route_count} GTFS route record(s).",
        ),
        GTFSFeatureObservation(
            feature_name="gtfs_trip_count",
            value=_normalized_count(trip_count, 200),
            units="normalized_static_feed_count",
            source_provenance=source_id,
            coverage_notes=f"Derived from {trip_count} GTFS trip record(s).",
        ),
        GTFSFeatureObservation(
            feature_name="gtfs_service_days_present",
            value=1.0 if service_days_present else 0.0,
            units="boolean_static_feed_presence",
            source_provenance=source_id,
            coverage_notes=(
                "Calendar or calendar_dates service structure present."
                if service_days_present
                else "No calendar or calendar_dates service structure present."
            ),
        ),
        GTFSFeatureObservation(
            feature_name="gtfs_transfer_proxy_count",
            value=_normalized_count(transfer_count, 20),
            units="normalized_static_feed_count",
            source_provenance=source_id,
            coverage_notes=(
                f"Derived from {transfer_count} repeated stop-name or parent_station "
                "transfer proxy record(s)."
            ),
        ),
        GTFSFeatureObservation(
            feature_name="gtfs_transit_coverage_indicator",
            value=1.0 if stop_count and route_count and trip_count and stop_time_count else 0.0,
            units="boolean_static_feed_presence",
            source_provenance=source_id,
            coverage_notes=(
                "Required GTFS route, stop, trip, and stop_time structures are present."
            ),
        ),
    )
    return GTFSFeedSummary(
        source_path=source_path,
        source_family="public_transit",
        source_type="public_static_feed",
        required_files_present=required_present,
        optional_files_present=optional_present,
        stop_count=stop_count,
        route_count=route_count,
        trip_count=trip_count,
        service_days_present=service_days_present,
        transfer_proxy_count=transfer_count,
        feature_observations=observations,
    )


def load_gtfs_feed(path: Path, source_id: str) -> GTFSFeedSummary:
    """Load a local GTFS static feed directory or zip without network access."""
    if path.is_dir():
        return _summarize_feed(path, path.as_posix(), source_id)
    if path.suffix.lower() != ".zip":
        raise GTFSValidationError(f"Unsupported GTFS input: {path}")
    with TemporaryDirectory() as temp_dir:
        with ZipFile(path) as archive:
            archive.extractall(temp_dir)
        return _summarize_feed(Path(temp_dir), path.as_posix(), source_id)


def validate_gtfs_feed(path: Path, source_id: str = "gtfs") -> dict[str, object]:
    """Validate a local GTFS feed and return a public-safe summary."""
    summary = load_gtfs_feed(path, source_id=source_id)
    return {
        "valid": True,
        "source_path": summary.source_path,
        "source_family": summary.source_family,
        "source_type": summary.source_type,
        "required_files_present": list(summary.required_files_present),
        "optional_files_present": list(summary.optional_files_present),
        "stop_count": summary.stop_count,
        "route_count": summary.route_count,
        "trip_count": summary.trip_count,
        "service_days_present": summary.service_days_present,
        "transfer_proxy_count": summary.transfer_proxy_count,
        "not_live_fetched": True,
    }
