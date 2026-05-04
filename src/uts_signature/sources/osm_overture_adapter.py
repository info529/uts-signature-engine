"""File-backed OSM/Overture-style adapter with no network access."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class SourceFeature:
    properties: dict[str, Any]
    geometry_type: str
    source_file: str


def load_geojson_features(path: Path) -> list[SourceFeature]:
    """Load local GeoJSON features from disk."""
    payload = json.loads(path.read_text())
    if payload.get("type") != "FeatureCollection":
        raise ValueError(f"Unsupported GeoJSON payload in {path}")

    features: list[SourceFeature] = []
    for feature in payload.get("features", []):
        geometry = feature.get("geometry") or {}
        features.append(
            SourceFeature(
                properties=dict(feature.get("properties") or {}),
                geometry_type=str(geometry.get("type", "unknown")),
                source_file=path.name,
            )
        )
    return features


def load_osm_overture_features(raw_files: tuple[Path, ...]) -> list[SourceFeature]:
    """Load local OSM/Overture-style files. GeoJSON is supported in Phase 03."""
    loaded: list[SourceFeature] = []
    for raw_file in raw_files:
        suffix = raw_file.suffix.lower()
        if suffix in {".geojson", ".json"}:
            loaded.extend(load_geojson_features(raw_file))
        elif suffix == ".parquet":
            raise ValueError("Local Parquet support is deferred; use GeoJSON for Phase 03.")
        else:
            raise ValueError(f"Unsupported local sample file type: {raw_file}")
    return loaded

