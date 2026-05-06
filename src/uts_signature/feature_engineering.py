"""Feature engineering for public-safe local source samples."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from uts_signature.schemas import DataGap
from uts_signature.sources.city_open_data_adapter import CityOpenDataObservation
from uts_signature.sources.gtfs_adapter import GTFSFeatureObservation
from uts_signature.sources.osm_overture_adapter import SourceFeature


@dataclass(frozen=True)
class ExtractedFeature:
    feature_name: str
    value: float
    units: str
    source_provenance: str
    coverage_notes: str


EXPECTED_PUBLIC_SAMPLE_FEATURES: tuple[str, ...] = (
    "building_density",
    "road_intersection_density",
    "transit_stop_density",
    "rail_station_proximity",
    "airport_proximity",
    "port_proximity",
    "hotel_density",
    "atm_bank_density",
    "commercial_poi_density",
    "public_wifi_proxy_density",
    "camera_indicator_density",
    "traffic_sensor_indicator_density",
    "government_facility_proximity",
    "public_event_venue_density",
    "parking_or_toll_infrastructure_density",
    "public_facility_density",
    "civic_infrastructure_indicator_density",
    "gtfs_stop_count",
    "gtfs_route_count",
    "gtfs_trip_count",
    "gtfs_service_days_present",
    "gtfs_transfer_proxy_count",
    "gtfs_transit_coverage_indicator",
)


def _has_any(properties: dict[str, Any], **expected: set[str]) -> bool:
    for key, values in expected.items():
        value = str(properties.get(key, "")).lower()
        if value and (not values or value in values):
            return True
    return False


def _count(features: list[SourceFeature], feature_name: str) -> int:
    total = 0
    for feature in features:
        properties = {key: str(value).lower() for key, value in feature.properties.items()}
        if feature_name == "building_density" and properties.get("building"):
            total += 1
        elif feature_name == "road_intersection_density" and properties.get("highway") in {
            "traffic_signals",
            "crossing",
            "mini_roundabout",
            "stop",
        }:
            total += 1
        elif feature_name == "transit_stop_density" and _has_any(
            properties,
            public_transport={"station", "platform", "stop_position"},
            highway={"bus_stop"},
            railway={"tram_stop", "halt"},
        ):
            total += 1
        elif feature_name == "rail_station_proximity" and properties.get("railway") == "station":
            total += 1
        elif feature_name == "airport_proximity" and properties.get("aeroway") in {
            "aerodrome",
            "terminal",
        }:
            total += 1
        elif feature_name == "port_proximity" and (
            properties.get("harbour") == "yes"
            or properties.get("amenity") in {"ferry_terminal"}
        ):
            total += 1
        elif feature_name == "hotel_density" and _has_any(
            properties,
            tourism={"hotel", "motel", "hostel"},
            building={"hotel"},
        ):
            total += 1
        elif feature_name == "atm_bank_density" and properties.get("amenity") in {"atm", "bank"}:
            total += 1
        elif feature_name == "commercial_poi_density" and (
            bool(properties.get("shop"))
            or properties.get("building") == "commercial"
            or properties.get("office") in {"financial", "company", "commercial"}
        ):
            total += 1
        elif feature_name == "public_wifi_proxy_density" and (
            properties.get("amenity") == "public_wifi"
            or properties.get("internet_access") in {"wlan", "yes"}
        ):
            total += 1
        elif feature_name == "camera_indicator_density" and (
            properties.get("surveillance")
            or properties.get("man_made") == "surveillance"
        ):
            total += 1
        elif feature_name == "traffic_sensor_indicator_density" and (
            properties.get("man_made") == "traffic_sensor"
            or properties.get("highway") == "traffic_signals"
        ):
            total += 1
        elif feature_name == "government_facility_proximity" and (
            properties.get("government")
            or properties.get("office") == "government"
            or properties.get("building") == "civic"
        ):
            total += 1
        elif feature_name == "public_event_venue_density" and (
            properties.get("amenity") in {"events_venue", "theatre", "arts_centre"}
            or properties.get("tourism") in {"attraction", "museum"}
        ):
            total += 1
        elif feature_name == "parking_or_toll_infrastructure_density" and (
            properties.get("amenity") == "parking"
            or properties.get("barrier") == "toll_booth"
        ):
            total += 1
    return total


def _normalized_value(count: int, total_features: int) -> float:
    if total_features <= 0:
        return 0.0
    return min(1.0, count / total_features * 4)


def extract_osm_overture_city_features(
    features: list[SourceFeature],
    source_id: str,
) -> tuple[list[ExtractedFeature], list[DataGap]]:
    """Extract coarse city-level feature candidates from local OSM/Overture features."""
    extracted: list[ExtractedFeature] = []
    gaps: list[DataGap] = []
    total_features = len(features)
    for feature_name in EXPECTED_PUBLIC_SAMPLE_FEATURES:
        count = _count(features, feature_name)
        if count == 0:
            gaps.append(
                DataGap(
                    vector="public_sample",
                    factor="source_coverage",
                    gap=f"{feature_name} unavailable in the local sample.",
                    impact=(
                        "Unavailable public-source feature is treated as a data gap, "
                        "not zero exposure."
                    ),
                )
            )
            continue
        extracted.append(
            ExtractedFeature(
                feature_name=feature_name,
                value=_normalized_value(count, total_features),
                units="normalized_count_per_local_sample",
                source_provenance=source_id,
                coverage_notes=(
                    f"Derived from {count} matching local feature(s) out of "
                    f"{total_features}; sample may be incomplete."
                ),
            )
        )
    return extracted, gaps


def extract_gtfs_city_features(
    observations: list[GTFSFeatureObservation],
    source_id: str,
) -> tuple[list[ExtractedFeature], list[DataGap]]:
    """Convert GTFS adapter observations into public-sample features."""
    extracted: list[ExtractedFeature] = []
    observed = {observation.feature_name for observation in observations}
    expected = {
        "gtfs_stop_count",
        "gtfs_route_count",
        "gtfs_trip_count",
        "gtfs_service_days_present",
        "gtfs_transfer_proxy_count",
        "gtfs_transit_coverage_indicator",
    }
    for observation in observations:
        if observation.value <= 0:
            continue
        extracted.append(
            ExtractedFeature(
                feature_name=observation.feature_name,
                value=observation.value,
                units=observation.units,
                source_provenance=observation.source_provenance or source_id,
                coverage_notes=observation.coverage_notes,
            )
        )

    gaps: list[DataGap] = []
    for feature_name in sorted(expected - observed):
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="source_coverage",
                gap=f"{feature_name} unavailable in the local GTFS sample.",
                impact=(
                    "Unavailable GTFS feature is treated as a data gap, not zero "
                    "exposure."
                ),
            )
        )
    if "gtfs_service_days_present" not in {feature.feature_name for feature in extracted}:
        gaps.append(
            DataGap(
                vector="travel",
                factor="activity_pattern",
                gap="GTFS service-day structure unavailable in the local sample.",
                impact=(
                    "Schedule structure is unknown; travel activity-pattern evidence "
                    "is incomplete."
                ),
            )
        )
    return extracted, gaps


def extract_city_open_data_features(
    observations: list[CityOpenDataObservation],
    source_id: str,
) -> tuple[list[ExtractedFeature], list[DataGap]]:
    """Convert municipal open data adapter observations into public-sample features."""
    extracted: list[ExtractedFeature] = []
    for observation in observations:
        if observation.value <= 0:
            continue
        extracted.append(
            ExtractedFeature(
                feature_name=observation.feature_name,
                value=observation.value,
                units=observation.units,
                source_provenance=observation.source_provenance or source_id,
                coverage_notes=(
                    f"{observation.coverage_notes} "
                    "No camera/feed/system access or telemetry is implied."
                ),
            )
        )

    gaps: list[DataGap] = []
    if not extracted:
        gaps.append(
            DataGap(
                vector="public_sample",
                factor="source_coverage",
                gap="No supported city_open_data records were available in the local sample.",
                impact=(
                    "Missing municipal datasets are treated as data gaps and coverage "
                    "limits, not zero exposure."
                ),
            )
        )
    return extracted, gaps
