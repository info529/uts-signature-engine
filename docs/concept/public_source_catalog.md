# Public Source Catalog

This catalog records open/public data sources that may support UTS exposure modeling after source governance review. It is derived from the user-provided PPA source-mining focus list and adjacent public-source equivalents. A separate local PPA checkout was not found in `/workspaces` during this pass, so no PPA mission logic, scenario configuration, proprietary label set, or narrative maneuver logic was copied.

The machine-readable catalog is `configs/public_source_catalog.yaml`.

## Scope

The catalog is planning documentation only. It does not implement live fetching, does not ingest data, does not add API keys, and does not treat synthetic data as model evidence.

Every future adapter must satisfy the data source policy:

- source provenance is documented
- license or terms are reviewed
- retrieval method and retrieval date are recorded
- source URL is recorded
- transformations and limitations are documented
- personal data is excluded
- protected scraping and private sources are excluded

## Tiers

Tier 1 sources are the best first candidates for governed public-source city feature ingestion:

- OpenStreetMap, Overpass, and OSMnx
- Overture Maps
- city open data portals after per-dataset review
- FCC Broadband Data Collection
- GTFS public transit feeds
- OpenSky Network after terms review
- public port and trade-route datasets after license review

Tier 2 sources may help later with digital, communications, transportation, and financial infrastructure context:

- public cloud region catalogs
- public data center listings
- undersea cable references
- internet outage and measurement portals
- public financial center and stock-exchange references
- public traffic flow and incident feeds

Tier 3 sources are broad contextual feeds. They are not first-choice baseline exposure sources:

- GDELT
- ACLED
- UCDP
- World Bank
- FRED
- EIA
- NASA FIRMS
- ReliefWeb
- SIPRI
- public RSS feeds

Rejected or deferred sources include prediction markets and analytics platforms that do not provide defensible baseline UTS exposure evidence:

- Polymarket
- Kalshi
- Dune

## Phase 03 File-Backed Adapter

Phase 03 implements an offline, non-fetching OpenStreetMap or Overture-style feature adapter contract. The adapter reads a small manifest-controlled local sample from `data/public_samples/` and does not call external APIs.

The first adapter should produce infrastructure-level features only, such as amenity density, street-network density, public transit stop density, and broad communications-infrastructure tags where available. It must not ingest personal data or infer private systems.

Missing feature families are data gaps, not zero exposure. The sample must include `source_manifest.yaml`, and raw files must be listed in that manifest.

## Phase 04 Import Workflow

Phase 04 adds a governed workflow for real user-provided public OSM/Overture-style exports. Files must be obtained outside the repository and placed in a sample directory with a completed `source_manifest.yaml`.

The manifest records license and terms status, required attribution text, retrieval method, retrieval date, retrieval tool, retrieval query or area, redistribution notes, derived-output license notes, raw-file declarations, and optional SHA-256 checksums. The import workflow rejects unmanifested files, high personal-data risk, non-public-safe manifests, synthetic test fixtures, unknown license status for public repo inclusion, and checksum mismatches.

No live fetching is enabled. Import reports are governance checks, not evidence claims.

## Phase 07 GTFS File-Backed Adapter

Phase 07 adds GTFS static feeds as a file-backed `public_transit` source family. The adapter reads only local GTFS directories or local `.zip` files that are governed by a source manifest. It does not download feeds, call agency APIs, or use realtime GTFS endpoints.

GTFS supports travel, visual/physical context, and RADR/fusion coverage through public transit schedule and stop structure. It does not provide rider data, payment data, device data, account data, or surveillance coverage. Missing required GTFS files are validation errors. Missing optional files or unavailable derived values become data gaps.

Any committed real GTFS sample must have feed-specific license or terms review, attribution text, retrieval metadata, manifest declaration, checksum coverage, public-repo safety status, and redistribution notes. Until a feed license is reviewed, GTFS raw data should remain outside the repository.

## Phase 08 Multi-Source Composition

Phase 08 adds a composition layer for governed public samples that contain multiple source families. A top-level `sample_manifest.yaml` describes the combined sample, geographic scope, included source families, and limitations. Each source family still has its own `source_manifest.yaml`, `raw/`, and `processed/` directory under `sources/<source_family>/`.

The initial supported multi-source families are OSM/Overture-style `geospatial_basemap` and file-backed GTFS `public_transit`. Composition is local-only: it validates manifests and raw-file declarations, calls the matching adapter for each source family, preserves per-source import reports and provenance, and merges observations into one scoring input.

Multi-source corroboration improves source-family coverage accounting, but it does not imply complete observability or real surveillance coverage. Missing source families remain data gaps. Real GTFS feeds remain deferred until feed-specific license, attribution, checksum, redistribution, and public-repo safety review are complete.

## Phase 09 City Open Data Adapter

Phase 09 adds a file-backed `city_open_data` source family for municipal open datasets such as public traffic sensor inventories, legally published public camera metadata, public Wi-Fi asset lists, parking or toll assets, public facilities, and civic infrastructure. The adapter reads only local manifest-governed GeoJSON, CSV, or JSON files and does not call municipal APIs or scrape portals.

City open data is a coverage proxy, not proof of active surveillance. Public camera metadata means published asset metadata only; it does not imply camera access, feed access, recognition capability, operational status, retention, telemetry, or surveillance coverage. Personal-data-like fields are rejected, and nonessential text fields are stripped from feature observations.

Real municipal datasets remain blocked from repository inclusion until dataset-specific license, attribution, redistribution, privacy, field, and public-repo safety review is complete.

## Source Governance Notes

Sources marked `requires_legal_or_license_review` or `public_repo_safe: requires_review` are not approved for repository data inclusion. They are only candidates for future review.

Sources with `requires_api_key: true` or `requires_api_key: unknown` are not mandatory defaults. Any future API key must be supplied by user environment, never committed.

Open/public status is not enough by itself. A source can be public and still be unsuitable because of license restrictions, personal-data risk, poor granularity, misleading inference risk, or operational misuse risk.
