"""File-backed municipal open data adapter with no network access."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SUPPORTED_DATASET_TYPES: tuple[str, ...] = (
    "traffic_sensors",
    "public_camera_metadata",
    "public_wifi_assets",
    "parking_or_toll_assets",
    "public_facilities",
    "civic_infrastructure",
    "unknown_public_assets",
)

DATASET_FEATURE_MAP: dict[str, str] = {
    "traffic_sensors": "traffic_sensor_indicator_density",
    "public_camera_metadata": "camera_indicator_density",
    "public_wifi_assets": "public_wifi_proxy_density",
    "parking_or_toll_assets": "parking_or_toll_infrastructure_density",
    "public_facilities": "public_facility_density",
    "civic_infrastructure": "civic_infrastructure_indicator_density",
    "unknown_public_assets": "civic_infrastructure_indicator_density",
}

PERSONAL_DATA_FIELD_MARKERS: tuple[str, ...] = (
    "account",
    "address",
    "email",
    "license_plate",
    "owner",
    "person",
    "phone",
    "plate",
    "user",
    "username",
)

ESSENTIAL_FIELDS: tuple[str, ...] = (
    "asset_type",
    "dataset_type",
    "feature_type",
    "id",
    "lat",
    "latitude",
    "lon",
    "longitude",
    "type",
)


class CityOpenDataValidationError(ValueError):
    """Raised when a local municipal open data file fails validation."""


@dataclass(frozen=True)
class CityOpenDataObservation:
    feature_name: str
    value: float
    units: str
    source_provenance: str
    dataset_type: str
    coverage_notes: str
    retained_field_names: tuple[str, ...]
    dropped_field_names: tuple[str, ...]
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class CityOpenDataSummary:
    source_files: tuple[str, ...]
    source_family: str
    source_type: str
    dataset_type: str
    record_count: int
    feature_observations: tuple[CityOpenDataObservation, ...]
    warnings: tuple[str, ...]
    not_live_fetched: bool = True


def _validate_dataset_type(dataset_type: str) -> str:
    if dataset_type not in SUPPORTED_DATASET_TYPES:
        allowed = ", ".join(SUPPORTED_DATASET_TYPES)
        raise CityOpenDataValidationError(
            f"Unsupported city open data dataset_type '{dataset_type}'. Allowed: {allowed}"
        )
    return dataset_type


def _personal_data_fields(record: dict[str, Any]) -> list[str]:
    flagged: list[str] = []
    for key in record:
        normalized = key.lower().replace("-", "_").replace(" ", "_")
        if any(marker in normalized for marker in PERSONAL_DATA_FIELD_MARKERS):
            flagged.append(key)
    return sorted(flagged)


def _sanitize_record(record: dict[str, Any]) -> tuple[dict[str, Any], tuple[str, ...]]:
    flagged = _personal_data_fields(record)
    if flagged:
        raise CityOpenDataValidationError(
            "City open data record contains personal-data-like field(s): "
            + ", ".join(flagged)
        )
    sanitized = {
        key: value
        for key, value in record.items()
        if key.lower().replace("-", "_").replace(" ", "_") in ESSENTIAL_FIELDS
    }
    dropped = tuple(sorted(set(record) - set(sanitized)))
    return sanitized, dropped


def _load_geojson(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text())
    if payload.get("type") != "FeatureCollection":
        raise CityOpenDataValidationError(f"Unsupported GeoJSON payload in {path}")
    return [dict(feature.get("properties") or {}) for feature in payload.get("features", [])]


def _load_json(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text())
    if isinstance(payload, list):
        return [dict(item or {}) for item in payload]
    if payload.get("type") == "FeatureCollection":
        return _load_geojson(path)
    if isinstance(payload.get("records"), list):
        return [dict(item or {}) for item in payload["records"]]
    raise CityOpenDataValidationError(f"Unsupported JSON payload in {path}")


def _load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _load_records(path: Path) -> list[dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix == ".geojson":
        return _load_geojson(path)
    if suffix == ".json":
        return _load_json(path)
    if suffix == ".csv":
        return _load_csv(path)
    raise CityOpenDataValidationError(f"Unsupported city open data file type: {path}")


def _normalized_value(count: int) -> float:
    if count <= 0:
        return 0.0
    return min(1.0, count / 50)


def load_city_open_data_files(
    raw_files: tuple[Path, ...],
    *,
    source_id: str,
    dataset_type: str,
) -> CityOpenDataSummary:
    """Load local municipal open data files and return public-safe observations."""
    dataset_type = _validate_dataset_type(dataset_type)
    sanitized_records: list[dict[str, Any]] = []
    dropped_fields: set[str] = set()
    for raw_file in raw_files:
        records = _load_records(raw_file)
        for record in records:
            sanitized, dropped = _sanitize_record(record)
            sanitized_records.append(sanitized)
            dropped_fields.update(dropped)

    record_count = len(sanitized_records)
    warnings = (
        (
            "Nonessential text fields were dropped before feature observation: "
            + ", ".join(sorted(dropped_fields))
        ),
        (
            "Published municipal metadata indicates documented public assets only; "
            "it does not imply operational status, access, capability, telemetry, "
            "retention, or surveillance coverage."
        ),
    )
    feature_name = DATASET_FEATURE_MAP[dataset_type]
    observation = CityOpenDataObservation(
        feature_name=feature_name,
        value=_normalized_value(record_count),
        units="normalized_public_municipal_asset_count",
        source_provenance=source_id,
        dataset_type=dataset_type,
        coverage_notes=(
            f"Derived from {record_count} local municipal open data record(s) for "
            f"dataset_type={dataset_type}. Published metadata is a coverage proxy only."
        ),
        retained_field_names=tuple(
            sorted({key for record in sanitized_records for key in record})
        ),
        dropped_field_names=tuple(sorted(dropped_fields)),
        warnings=warnings,
    )
    return CityOpenDataSummary(
        source_files=tuple(path.as_posix() for path in raw_files),
        source_family="city_open_data",
        source_type="public_municipal_dataset",
        dataset_type=dataset_type,
        record_count=record_count,
        feature_observations=(observation,),
        warnings=warnings,
    )


def validate_city_open_data_files(
    raw_files: tuple[Path, ...],
    *,
    source_id: str = "city_open_data",
    dataset_type: str,
) -> dict[str, object]:
    """Validate local municipal open data files and return a public-safe summary."""
    summary = load_city_open_data_files(
        raw_files,
        source_id=source_id,
        dataset_type=dataset_type,
    )
    return {
        "valid": True,
        "source_files": list(summary.source_files),
        "source_family": summary.source_family,
        "source_type": summary.source_type,
        "dataset_type": summary.dataset_type,
        "record_count": summary.record_count,
        "warnings": list(summary.warnings),
        "not_live_fetched": True,
    }
