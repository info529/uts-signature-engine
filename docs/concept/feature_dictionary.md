# Feature Dictionary

This dictionary describes candidate public-source features for future UTS scoring. It is not an ingestion implementation and does not validate any source as evidence.

Phase 03 implements local file-backed extraction for OSM/Overture-style GeoJSON samples. The implementation supports available feature families and reports unavailable feature families as data gaps.

Phase 04 does not add new feature families. It adds import governance for real externally downloaded public OSM/Overture-style files: manifests must declare raw files, source provenance, license and attribution details, and checksums before the Phase 03 feature extraction path is used. Missing imported feature families remain data gaps, not zero exposure.

Phase 06 uses this dictionary as the expected feature-family list for coverage-aware public-sample scoring. Observed feature families contribute raw local intensity. Missing feature families create data gaps and dampen final scores; they are not treated as zero exposure evidence.

## Geospatial Basemap Features

- `amenity_density_by_category`: Count or density of public OSM or Overture place categories in an analysis area.
- `building_footprint_density`: Density or coverage of public building footprints.
- `road_and_path_network_density`: Public street, path, and road network length per area.
- `road_intersection_density`: Count of public road intersections per area.
- `public_facility_counts`: Counts of civic, transport, health, education, or public service facilities.

Likely vectors: `visual_physical`, `travel`, `electronic_signals`.

Likely factors: `visibility`, `networks_infrastructure`, `geospatial_context`, `devices_artifacts`.

## Transportation Features

- `transit_stop_density`: GTFS or public map stop counts per area.
- `route_density`: Public transit route count or route length per area.
- `service_frequency_bins`: Coarse scheduled service frequency categories.
- `transfer_hub_count`: Count of public transit hubs or high-connectivity transfer nodes.
- `gtfs_stop_count`: Count of stops in a local GTFS static feed.
- `gtfs_stop_density`: GTFS stop density when area metadata is available.
- `gtfs_route_count`: Count of routes in a local GTFS static feed.
- `gtfs_trip_count`: Count of trips in a local GTFS static feed.
- `gtfs_service_days_present`: Whether `calendar.txt` or `calendar_dates.txt` schedule structure is present.
- `gtfs_transfer_proxy_count`: Count of repeated stop names or shared `parent_station` values as a transfer proxy.
- `gtfs_transit_coverage_indicator`: Indicator that required GTFS route, stop, trip, and stop-time structures are present.
- `route_network_density`: GTFS route-network intensity proxy.
- `transit_service_intensity`: GTFS trip and service calendar intensity proxy.
- `travel_network_observability_proxy`: Public transit schedule structure proxy for travel-network coverage.
- `public_air_traffic_density`: Aggregated public aviation activity density, if terms permit.
- `port_facility_presence`: Public port, ferry, cargo, or terminal presence.
- `rail_station_proximity`: Presence of public rail station features in a local sample.
- `airport_proximity`: Presence of public aviation infrastructure features in a local sample.
- `port_proximity`: Presence of public port or ferry terminal features in a local sample.
- `hotel_density`: Count or density of public hotel-related POIs.
- `parking_or_toll_infrastructure_density`: Count or density of public parking or toll features.

Likely vectors: `travel`, `visual_physical`, `electronic_signals`.

Likely factors: `activity_pattern`, `networks_infrastructure`, `geospatial_context`, `devices_artifacts`.

## Communications and Digital Infrastructure Features

- `fixed_broadband_availability_by_area`: FCC fixed broadband availability summarized by area.
- `mobile_broadband_technology_presence`: FCC mobile technology availability summarized by area.
- `provider_count_by_area`: Count of public broadband providers by area.
- `cloud_region_presence_by_metro`: Public cloud region presence by metro.
- `data_center_presence`: Public data center or interconnection facility presence after license review.
- `cable_landing_station_proximity`: Distance band to public undersea cable landing stations after license review.
- `outage_frequency_by_country_or_region`: Aggregate internet outage or disruption context.

Likely vectors: `electronic_signals`, `online_activity_services`, `cyber_financial`, `radr_fusion`.

Likely factors: `networks_infrastructure`, `geospatial_context`, `architecture_fusion_maturity`, `retention_resolution`.

## Civic and Public Open Data Features

- `public_wifi_locations_if_available`: Public Wi-Fi locations from city open data after review.
- `permitted_public_camera_metadata_if_non_sensitive`: Non-sensitive public camera metadata only if license and safety review permit.
- `curb_and_traffic_asset_counts`: Public traffic assets, sensors, signals, or curb assets after review.
- `public_facility_counts`: Public facilities from city open data or public basemaps.
- `traffic_sensor_indicator_density`: Count or density proxy for published municipal traffic sensor metadata.
- `camera_indicator_density`: Count or density proxy for legally published public camera metadata only; no access or capability implied.
- `public_wifi_proxy_density`: Count or density proxy for published public Wi-Fi asset metadata.
- `parking_or_toll_infrastructure_density`: Count or density proxy for published parking or toll asset metadata.
- `public_facility_density`: Count or density proxy for public facility records from reviewed municipal datasets.
- `civic_infrastructure_indicator_density`: Count or density proxy for reviewed civic infrastructure metadata.

Likely vectors: `visual_physical`, `travel`, `electronic_signals`, `online_activity_services`, `radr_fusion`.

Likely factors: `visibility`, `networks_infrastructure`, `geospatial_context`, `activity_pattern`, `retention_resolution`, `architecture_fusion_maturity`.

Phase 09 municipal features describe published public asset metadata only. They do not imply operational status, access, telemetry, retention, recognition capability, or real surveillance coverage.

## Phase 10 H3 Spatial Indexing

Phase 10 adds spatial aggregation for feature observations that include usable coordinates in governed local files.

- OSM/Overture-style point features are assigned directly to H3 cells.
- OSM/Overture-style polygon or line features are assigned by centroid approximation.
- GTFS stop records with `stop_lat` and `stop_lon` are assigned to H3 cells as public transit stop observations.
- City open data GeoJSON records and CSV/JSON records with latitude/longitude fields are assigned to H3 cells according to their manifest `dataset_type`.
- Source-level aggregates and records without usable geometry are preserved as non-spatial observations.

H3 cell summaries contain feature names, feature counts, source families present, provenance references, data gaps, and limitations. These summaries are public-source spatial aggregation only. They are not surveillance coverage claims and are not cell-level UTS scores.

## Phase 11 Point-Radius Feature Query

Phase 11 uses coordinate-bearing H3-indexed observations as local feature evidence for a point-radius query.

- Observations inside the query radius become selected local feature observations.
- Observations outside the query radius are excluded from local scoring.
- Non-spatial source-level aggregates and missing-geometry records are retained as context only.
- Selected local observations are aggregated by feature name into bounded scoring inputs.
- Missing feature families and missing selected source families become data gaps.

The selected feature summary is a public-source local observation summary only. It is not proof of complete local observability, operational status, or surveillance coverage.

## Phase 12 H3 Cell-Level Feature Scoring

Phase 12 converts each H3 cell's coordinate-bearing public-source observations into bounded local feature summaries for UTS/VANGUARD scoring.

- Cell feature values are normalized counts from observations assigned to that H3 cell.
- Source-level aggregates and missing-geometry records remain non-spatial context only.
- Missing expected source families create source-coverage data gaps.
- Missing expected feature families create feature-coverage data gaps.
- Sparse cells and single-source cells are dampened.
- RADR/fusion remains strongly dampened unless multiple source families are present in the cell.

H3 cell-level feature scoring is not map rendering and is not evidence of actual surveillance coverage. Missing data means uncertainty, not low exposure.

## Phase 13 Route Feature Scoring

Phase 13 uses coordinate-bearing H3-indexed observations as local evidence for an ordered route.

- Route JSON contains a route id/name and ordered latitude/longitude points.
- Route segments are sampled as straight lines; no routing engine or map matching is used.
- Sampled route points are converted to H3 cells.
- Coordinate-bearing observations within the route buffer are counted as nearby route observations.
- Non-spatial aggregates and missing-geometry records remain route context only.
- Missing source families and feature families create data gaps.
- Sparse and single-source route segments reduce confidence.
- Route-level scores aggregate H3 cell scores with a max-by-vector rule and preserve peak cells.

Route feature scoring estimates public-source feature exposure along the supplied coordinate sequence. It is not route visualization, surveillance coverage, operational status, or complete observability. Missing data means uncertainty, not low exposure.

## Contextual Features

- `public_news_event_volume`: Aggregated public news-event volume by area.
- `regional_disruption_context`: Broad contextual disruption indicator from public event or humanitarian sources.
- `internet_penetration_national`: National-level internet penetration context.
- `mobile_subscription_rate`: National-level mobile subscription context.
- `energy_infrastructure_context`: Public energy infrastructure or market-region context.

Likely vectors: `radr_fusion`, `online_activity_services`, `cyber_financial`, `travel`.

Likely factors: `activity_pattern`, `geospatial_context`, `architecture_fusion_maturity`.

## Exclusions

## Phase 08 Aggregation Rules

Multi-source composition preserves every source-specific feature observation in output provenance before creating the bounded scoring input.

- Count-like observations are summed only when units are compatible and the source families measure distinct things.
- Indicator observations use max so any reviewed source can indicate presence without hidden weighting.
- Density observations remain source-specific unless a compatible area denominator is available; current scoring uses a documented bounded max rather than inventing a combined denominator.
- Conflicting duplicate feature names preserve both observations and emit an aggregation warning.
- Missing source families create data gaps and coverage dampening, not zero exposure evidence.

No ML, Bayesian weighting, factor graphs, or hidden source weighting are used in Phase 08.

The following are not valid baseline UTS features for this public repository:

- personal records
- account-level records
- credential, wallet, transaction, passenger, vehicle, or device-level records
- protected or scraped data
- private, leaked, classified, proprietary, or non-public data
- prediction-market narratives as exposure evidence
- synthetic data as model evidence
