"""H3 spatial indexing for governed file-backed public samples."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml
from shapely.geometry import shape

from uts_signature.feature_engineering import _has_any
from uts_signature.h3_grid import lat_lon_to_h3_cell, validate_h3_resolution
from uts_signature.schemas import (
    DataGap,
    H3CellFeatureSummary,
    H3GridRunMetadata,
    H3IndexedFeatureObservation,
    SpatialIndexingResult,
)
from uts_signature.sources.city_open_data_adapter import DATASET_FEATURE_MAP
from uts_signature.sources.composition import (
    compose_public_sample,
    composed_source_provenance,
)

SPATIAL_LIMITATIONS: tuple[str, ...] = (
    "H3 indexing is spatial aggregation of public-source feature observations only; "
    "it is not surveillance coverage.",
    "Polygon features are assigned by centroid approximation in Phase 10.",
    "Missing geometry is preserved as a non-spatial observation or data gap, not a zero.",
    "Cell-level UTS scoring, point-radius scoring, and map generation are deferred.",
)


def _float_or_none(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _lat_lon_from_properties(properties: dict[str, Any]) -> tuple[float, float] | None:
    lat = _float_or_none(properties.get("lat") or properties.get("latitude"))
    lon = _float_or_none(
        properties.get("lon") or properties.get("lng") or properties.get("longitude")
    )
    if lat is None or lon is None:
        return None
    if lat < -90 or lat > 90 or lon < -180 or lon > 180:
        return None
    return lat, lon


def _centroid_from_geometry(geometry: dict[str, Any] | None) -> tuple[float, float] | None:
    if not geometry:
        return None
    geom = shape(geometry)
    if geom.is_empty:
        return None
    centroid = geom.centroid
    return float(centroid.y), float(centroid.x)


def _geojson_features(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text())
    if payload.get("type") != "FeatureCollection":
        raise ValueError(f"Unsupported GeoJSON payload in {path}")
    return [dict(feature or {}) for feature in payload.get("features", [])]


def _json_records(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text())
    if isinstance(payload, list):
        return [dict(item or {}) for item in payload]
    if payload.get("type") == "FeatureCollection":
        return _geojson_features(path)
    if isinstance(payload.get("records"), list):
        return [dict(item or {}) for item in payload["records"]]
    raise ValueError(f"Unsupported JSON payload in {path}")


def _csv_records(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _manifest_extra(source_path: Path) -> dict[str, Any]:
    return yaml.safe_load((source_path / "source_manifest.yaml").read_text()) or {}


def _osm_feature_names(properties: dict[str, Any]) -> tuple[str, ...]:
    normalized = {key: str(value).lower() for key, value in properties.items()}
    names: list[str] = []
    if normalized.get("building"):
        names.append("building_density")
    if normalized.get("highway") in {"traffic_signals", "crossing", "mini_roundabout", "stop"}:
        names.append("road_intersection_density")
    if _has_any(
        normalized,
        public_transport={"station", "platform", "stop_position"},
        highway={"bus_stop"},
        railway={"tram_stop", "halt"},
    ):
        names.append("transit_stop_density")
    if normalized.get("railway") == "station":
        names.append("rail_station_proximity")
    if normalized.get("aeroway") in {"aerodrome", "terminal"}:
        names.append("airport_proximity")
    if normalized.get("harbour") == "yes" or normalized.get("amenity") == "ferry_terminal":
        names.append("port_proximity")
    if _has_any(normalized, tourism={"hotel", "motel", "hostel"}, building={"hotel"}):
        names.append("hotel_density")
    if normalized.get("amenity") in {"atm", "bank"}:
        names.append("atm_bank_density")
    if normalized.get("shop") or normalized.get("building") == "commercial":
        names.append("commercial_poi_density")
    if normalized.get("amenity") == "public_wifi" or normalized.get("internet_access") in {
        "wlan",
        "yes",
    }:
        names.append("public_wifi_proxy_density")
    if normalized.get("surveillance") or normalized.get("man_made") == "surveillance":
        names.append("camera_indicator_density")
    if (
        normalized.get("man_made") == "traffic_sensor"
        or normalized.get("highway") == "traffic_signals"
    ):
        names.append("traffic_sensor_indicator_density")
    if normalized.get("government") or normalized.get("office") == "government":
        names.append("government_facility_proximity")
    if normalized.get("amenity") in {"events_venue", "theatre", "arts_centre"}:
        names.append("public_event_venue_density")
    if normalized.get("amenity") == "parking" or normalized.get("barrier") == "toll_booth":
        names.append("parking_or_toll_infrastructure_density")
    return tuple(sorted(set(names)))


def _observation(
    *,
    feature_name: str,
    source_family: str,
    source_provenance: str,
    provenance_ref: str,
    h3_resolution: int,
    latitude: float | None,
    longitude: float | None,
    geometry_type: str | None,
    geometry_handling: str,
    limitations: list[str] | None = None,
) -> H3IndexedFeatureObservation:
    h3_cell = (
        lat_lon_to_h3_cell(latitude, longitude, h3_resolution)
        if latitude is not None and longitude is not None
        else None
    )
    return H3IndexedFeatureObservation(
        feature_name=feature_name,
        source_family=source_family,
        source_provenance=source_provenance,
        provenance_ref=provenance_ref,
        h3_resolution=h3_resolution,
        h3_cell=h3_cell,
        latitude=latitude,
        longitude=longitude,
        geometry_type=geometry_type,
        geometry_handling=geometry_handling,
        limitations=limitations or [],
    )


def _geojson_position(
    feature: dict[str, Any],
) -> tuple[float | None, float | None, str | None, str, list[str]]:
    properties = dict(feature.get("properties") or {})
    geometry = feature.get("geometry")
    geometry_type = str((geometry or {}).get("type", "unknown"))
    from_properties = _lat_lon_from_properties(properties)
    if from_properties is not None:
        return (*from_properties, geometry_type, "point_coordinates", [])
    centroid = _centroid_from_geometry(geometry)
    if centroid is None:
        return None, None, geometry_type, "missing_geometry", []
    if geometry_type == "Point":
        return (*centroid, geometry_type, "point_coordinates", [])
    return (
        *centroid,
        geometry_type,
        "centroid_approximation",
        ["Polygon or line geometry was assigned by centroid approximation."],
    )


def _extract_osm_spatial_observations(
    source_path: Path,
    raw_files: tuple[Path, ...],
    source_id: str,
    h3_resolution: int,
) -> tuple[list[H3IndexedFeatureObservation], list[H3IndexedFeatureObservation]]:
    indexed: list[H3IndexedFeatureObservation] = []
    non_spatial: list[H3IndexedFeatureObservation] = []
    for raw_file in raw_files:
        if raw_file.suffix.lower() not in {".geojson", ".json"}:
            continue
        for index, feature in enumerate(_geojson_features(raw_file), start=1):
            properties = dict(feature.get("properties") or {})
            feature_names = _osm_feature_names(properties)
            if not feature_names:
                continue
            lat, lon, geometry_type, handling, limitations = _geojson_position(feature)
            provenance_ref = (
                f"{source_path.name}/{raw_file.relative_to(source_path).as_posix()}#feature-{index}"
            )
            for feature_name in feature_names:
                observation = _observation(
                    feature_name=feature_name,
                    source_family="geospatial_basemap",
                    source_provenance=source_id,
                    provenance_ref=provenance_ref,
                    h3_resolution=h3_resolution,
                    latitude=lat,
                    longitude=lon,
                    geometry_type=geometry_type,
                    geometry_handling=handling,
                    limitations=limitations,
                )
                (indexed if observation.h3_cell else non_spatial).append(observation)
    return indexed, non_spatial


def _gtfs_stop_records(feed_path: Path) -> list[dict[str, str]]:
    with (feed_path / "stops.txt").open(newline="", encoding="utf-8-sig") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _extract_gtfs_spatial_observations(
    source_path: Path,
    raw_files: tuple[Path, ...],
    source_id: str,
    h3_resolution: int,
) -> tuple[list[H3IndexedFeatureObservation], list[H3IndexedFeatureObservation]]:
    indexed: list[H3IndexedFeatureObservation] = []
    non_spatial: list[H3IndexedFeatureObservation] = []
    feed_dirs = sorted({path.parent for path in raw_files if path.name == "stops.txt"})
    for feed_dir in feed_dirs:
        for index, stop in enumerate(_gtfs_stop_records(feed_dir), start=1):
            lat_lon = _lat_lon_from_properties(
                {"lat": stop.get("stop_lat"), "lon": stop.get("stop_lon")}
            )
            provenance_ref = (
                f"{source_path.name}/{(feed_dir / 'stops.txt').relative_to(source_path).as_posix()}"
                f"#stop-{index}"
            )
            lat = lat_lon[0] if lat_lon else None
            lon = lat_lon[1] if lat_lon else None
            observation = _observation(
                feature_name="gtfs_stop_count",
                source_family="public_transit",
                source_provenance=source_id,
                provenance_ref=provenance_ref,
                h3_resolution=h3_resolution,
                latitude=lat,
                longitude=lon,
                geometry_type="Point" if lat_lon else None,
                geometry_handling="point_coordinates" if lat_lon else "missing_geometry",
            )
            (indexed if observation.h3_cell else non_spatial).append(observation)
    return indexed, non_spatial


def _extract_city_open_data_spatial_observations(
    source_path: Path,
    raw_files: tuple[Path, ...],
    source_id: str,
    h3_resolution: int,
) -> tuple[list[H3IndexedFeatureObservation], list[H3IndexedFeatureObservation]]:
    dataset_type = str(_manifest_extra(source_path).get("dataset_type", "unknown_public_assets"))
    feature_name = DATASET_FEATURE_MAP.get(dataset_type, "civic_infrastructure_indicator_density")
    indexed: list[H3IndexedFeatureObservation] = []
    non_spatial: list[H3IndexedFeatureObservation] = []
    for raw_file in raw_files:
        suffix = raw_file.suffix.lower()
        if suffix == ".geojson":
            records = _geojson_features(raw_file)
        elif suffix == ".json":
            records = _json_records(raw_file)
        elif suffix == ".csv":
            records = _csv_records(raw_file)
        else:
            continue
        for index, record in enumerate(records, start=1):
            properties = dict(record.get("properties") or record)
            if record.get("type") == "Feature":
                lat, lon, geometry_type, handling, limitations = _geojson_position(record)
            else:
                lat_lon = _lat_lon_from_properties(properties)
                lat = lat_lon[0] if lat_lon else None
                lon = lat_lon[1] if lat_lon else None
                geometry_type = "Point" if lat_lon else None
                handling = "point_coordinates" if lat_lon else "missing_geometry"
                limitations = []
            provenance_ref = (
                f"{source_path.name}/{raw_file.relative_to(source_path).as_posix()}#record-{index}"
            )
            observation = _observation(
                feature_name=feature_name,
                source_family="city_open_data",
                source_provenance=source_id,
                provenance_ref=provenance_ref,
                h3_resolution=h3_resolution,
                latitude=lat,
                longitude=lon,
                geometry_type=geometry_type,
                geometry_handling=handling,
                limitations=limitations,
            )
            (indexed if observation.h3_cell else non_spatial).append(observation)
    return indexed, non_spatial


def _source_spatial_observations(
    source_path: Path,
    raw_files: tuple[Path, ...],
    source_family: str,
    source_id: str,
    h3_resolution: int,
) -> tuple[list[H3IndexedFeatureObservation], list[H3IndexedFeatureObservation]]:
    if source_family == "geospatial_basemap":
        return _extract_osm_spatial_observations(
            source_path,
            raw_files,
            source_id,
            h3_resolution,
        )
    if source_family == "public_transit":
        return _extract_gtfs_spatial_observations(
            source_path,
            raw_files,
            source_id,
            h3_resolution,
        )
    if source_family == "city_open_data":
        return _extract_city_open_data_spatial_observations(
            source_path,
            raw_files,
            source_id,
            h3_resolution,
        )
    return [], []


def _cell_summaries(
    indexed_observations: list[H3IndexedFeatureObservation],
    h3_resolution: int,
) -> list[H3CellFeatureSummary]:
    grouped: dict[str, list[H3IndexedFeatureObservation]] = defaultdict(list)
    for observation in indexed_observations:
        if observation.h3_cell:
            grouped[observation.h3_cell].append(observation)

    summaries: list[H3CellFeatureSummary] = []
    for h3_cell, observations in sorted(grouped.items()):
        counts: dict[str, int] = defaultdict(int)
        limitations: set[str] = set()
        for observation in observations:
            counts[observation.feature_name] += 1
            limitations.update(observation.limitations)
        summaries.append(
            H3CellFeatureSummary(
                h3_resolution=h3_resolution,
                h3_cell=h3_cell,
                feature_names=sorted(counts),
                feature_counts=dict(sorted(counts.items())),
                source_families_present=sorted(
                    {observation.source_family for observation in observations}
                ),
                provenance_refs=sorted(
                    {observation.provenance_ref for observation in observations}
                ),
                data_gaps=[],
                limitations=sorted(limitations),
            )
        )
    return summaries


def _spatial_data_gaps(
    non_spatial_observations: list[H3IndexedFeatureObservation],
) -> list[DataGap]:
    if not non_spatial_observations:
        return []
    return [
        DataGap(
            vector="public_sample",
            factor="geospatial_context",
            gap=(
                f"{len(non_spatial_observations)} feature observation(s) lacked usable "
                "coordinates for H3 assignment."
            ),
            impact=(
                "Missing geometry is retained as non-spatial evidence and uncertainty, "
                "not converted to low exposure."
            ),
        )
    ]


def spatially_index_public_sample(
    sample_path: Path,
    *,
    h3_resolution: int,
) -> SpatialIndexingResult:
    """Assign public-sample feature observations to H3 cells without network access."""
    h3_resolution = validate_h3_resolution(h3_resolution)
    composed = compose_public_sample(sample_path)
    indexed: list[H3IndexedFeatureObservation] = []
    non_spatial: list[H3IndexedFeatureObservation] = []

    for source in composed.sources:
        source_indexed, source_non_spatial = _source_spatial_observations(
            source.source_path,
            source.raw_files,
            source.manifest.source_family,
            source.manifest.source_id,
            h3_resolution,
        )
        indexed.extend(source_indexed)
        non_spatial.extend(source_non_spatial)

    for feature in composed.aggregated_features:
        non_spatial.append(
            _observation(
                feature_name=feature.feature_name,
                source_family="aggregated_public_sample",
                source_provenance=feature.source_provenance,
                provenance_ref=f"{composed.layout_type}/aggregated/{feature.feature_name}",
                h3_resolution=h3_resolution,
                latitude=None,
                longitude=None,
                geometry_type=None,
                geometry_handling="source_level_aggregate",
                limitations=[
                    "Source-level aggregate feature retained outside H3 cells because it "
                    "does not identify a precise feature geometry."
                ],
            )
        )

    cell_summaries = _cell_summaries(indexed, h3_resolution)
    data_gaps = [*composed.data_gaps, *_spatial_data_gaps(non_spatial)]
    run_metadata = H3GridRunMetadata(
        h3_resolution=h3_resolution,
        sample_layout_type=composed.layout_type,
        source_families_present=list(composed.source_families_present),
        indexed_observation_count=len(indexed),
        non_spatial_observation_count=len(non_spatial),
        h3_cell_count=len(cell_summaries),
    )
    return SpatialIndexingResult(
        sample_path=sample_path.as_posix(),
        sample_layout_type=composed.layout_type,
        source_families_present=list(composed.source_families_present),
        h3_resolution=h3_resolution,
        indexed_observations=indexed,
        non_spatial_observations=non_spatial,
        cell_summaries=cell_summaries,
        run_metadata=run_metadata,
        data_gaps=data_gaps,
        limitations=list(SPATIAL_LIMITATIONS),
        provenance={
            "sample_path": sample_path.as_posix(),
            "layout_type": composed.layout_type,
            "sources": composed_source_provenance(composed),
            "coverage_claim": "none",
            "not_live_fetched": True,
        },
    )
