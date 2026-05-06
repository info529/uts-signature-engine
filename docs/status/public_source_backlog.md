# Public Source Backlog

## Phase 02 Candidates

- Define a source manifest schema for public-source city feature samples.
- Add a non-fetching OpenStreetMap or Overture sample reader that reads local governed extracts only.
- Add source validation for provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations.
- Add feature extraction tests for infrastructure-level city features.
- Add public-repo safety checks for public sample files.

## Phase 03 File-Backed Adapter

- Add tests for invalid manifests and undeclared raw files.
- Add local GeoJSON extraction for OSM/Overture-style properties.
- Add CLI commands for manifest validation, feature extraction, and public-sample scoring.
- Keep Parquet, live Overpass, OSMnx, and Overture fetching deferred.

## Phase 04 Import Workflow

- Complete. Added source-manifest fields for attribution, source license, source terms, downloader, retrieval tool, retrieval query or area, checksums, public-repo inclusion, redistribution notes, and derived-output license notes.
- Complete. Added import reports that identify declared files, undeclared files, missing files, checksum status, source status, and public-repo safety status.
- Complete. Added a copyable public geospatial sample template without real city data.
- Keep live fetching disabled.

## Phase 05 First Real Public Sample

- Complete. Onboarded `osm_portland_me_monument_square`, a small OpenStreetMap-derived GeoJSON sample retrieved through a manual Overpass API query outside application code.
- License/terms status: known ODbL with OpenStreetMap attribution and redistribution notes documented in `source_manifest.yaml`.
- Public-repo status: included raw GeoJSON retains only coarse public tag keys needed by the adapter and excludes names, addresses, contact fields, contributor metadata, timestamps, versions, user IDs, and changeset metadata.
- Validation status: import-report, checksum, feature extraction, scoring, focused tests, ruff, and full pytest pass on the Phase 05 branch.
- Remaining work: city open data portals, GTFS feeds, OpenSky, public port/trade datasets, data center, cable, traffic, and financial center datasets still require source-specific review before use.

## Phase 06 Coverage-Aware Scoring

- Complete. Public-sample scoring now separates raw observed local intensity from coverage-adjusted final scores.
- Complete. Coverage metadata reports observed and missing feature families, present and missing source families, geographic scope limitation notes, coverage ratio, confidence cap, dampening factor, and dampening reason.
- Complete. Single-source OSM samples are useful for proving the file-backed path, but sparse source-family diversity and tiny geographic scope dampen final UTS scores and confidence.
- Complete. RADR/fusion is additionally dampened when cross-source corroboration is sparse.
- Remaining work: future sources should add reviewed source-family diversity before confidence or final scores can rise.

## Phase 07 GTFS Source Family Adapter

- Complete. Added a file-backed GTFS static feed adapter for local directories and `.zip` files.
- Complete. Added `public_transit` source-family detection, aggregate GTFS feature extraction, public-sample scoring integration, GTFS validation CLI output, and fixture-only tests.
- Real-feed status: deferred. No real GTFS raw feed was committed because agency feed licenses and redistribution terms require feed-specific review.
- Template added: `data/public_samples/_TEMPLATE_gtfs_public_transit_sample/`.
- License/terms blocker: before committing any real GTFS feed, confirm public-repo redistribution, attribution requirements, source URL, retrieval metadata, raw-file checksums, and limitations in `source_manifest.yaml`.

## Phase 08 Multi-Source Composition

- Complete. Added explicit composition for public samples with multiple governed source families.
- Complete. Added `public-sample inspect` for layout type, detected source families, per-source import reports, undeclared and missing raw files, license/public-repo safety status, and score readiness.
- Complete. Composition preserves source-specific observations and provenance while creating bounded aggregated scoring features with documented warnings.
- Complete. OSM/Overture and GTFS can be combined from file-backed manifests without live fetching.
- Remaining work: add real GTFS only after feed-specific license and redistribution review; add future source families only after source-specific governance review.

## Phase 09 City Open Data Adapter

- Complete. Added a file-backed `city_open_data` adapter for local GeoJSON, CSV, and JSON files.
- Complete. Added dataset-type mapping for traffic sensors, public camera metadata, public Wi-Fi assets, parking or toll assets, public facilities, civic infrastructure, and unknown public assets.
- Complete. Integrated city open data with multi-source composition, coverage-aware scoring, provenance, and validation CLI output.
- Complete. Added fixture-only camera metadata and traffic sensor samples under `tests/fixtures/`.
- Real-dataset status: deferred. No real municipal datasets were committed because licenses, redistribution terms, privacy, and field safety require dataset-specific review.
- Safety blocker: public camera metadata must mean published public asset metadata only; do not add feeds, credentials, access logic, private CCTV, recognition capability claims, operational status claims, or surveillance tasking.

## Phase 10 H3 Geospatial Indexing

- Complete. Added H3 cell assignment for coordinate-bearing observations from file-backed `geospatial_basemap`, `public_transit`, and `city_open_data` samples.
- Preserve non-spatial observations when coordinates or geometry are unavailable.
- Treat missing geometry as a data gap, not zero exposure.
- Document centroid approximation for polygon or line geometry.
- Keep outputs to JSON summaries with provenance and limitations; do not generate map files or compute cell-level UTS scores.

## Phase 11 Point-Radius Public-Sample Query

- Complete. Added point-radius filtering and scoring for already-imported public samples.
- Query inputs are latitude, longitude, radius in meters, and optional H3 resolution.
- Coordinate-bearing observations inside the radius become local feature evidence.
- Non-spatial observations remain context only and do not increase local scores.
- Missing observations, source families, and feature families become data gaps.
- Output remains JSON with provenance, limitations, no live fetching, and no coverage claim.

## Phase 12 H3 Cell-Level Public-Sample Scoring

- Complete. Added H3 cell-level scoring for already-imported public samples.
- Coordinate-bearing observations assigned to an H3 cell become local cell evidence.
- Non-spatial aggregates and missing-geometry records remain context only and do not increase cell scores.
- Missing observations, source families, and feature families become data gaps.
- Sparse and single-source cells are dampened, and RADR/fusion remains strongly dampened without multiple cell-local source families.
- Output remains JSON with provenance, limitations, no live fetching, and no coverage claim.

## Phase 13 Route Exposure Public-Sample Scoring

- Complete. Added route scoring for already-imported public samples and local route JSON files.
- Ordered route coordinates are sampled into H3 cells without live routing, geocoding, or map matching.
- Coordinate-bearing observations near the route buffer become route-local evidence.
- Non-spatial aggregates and missing-geometry records remain context only and do not increase route scores.
- Missing route cells, observations, source families, and feature families become data gaps.
- Route aggregation uses max-by-vector over traversed or nearby scored H3 cells and preserves peak H3 cells.
- Output remains JSON with segment summaries, provenance, limitations, no live fetching, and no coverage claim.

## Review Before Use

- City open data portals require per-dataset license, privacy, and field review.
- GTFS feeds require agency license review.
- OpenSky requires terms and fair-use review before any adapter.
- Public port and trade-route datasets require source-specific license review.
- Data center, undersea cable, traffic, and financial center datasets require reuse and sensitivity review.

## Later Candidates

- Internet outage indicators for broad digital infrastructure context.
- Public cloud and data-center indicators for architecture maturity context.
- GDELT, ACLED, UCDP, ReliefWeb, and RSS feeds for contextual reporting only.
- World Bank, FRED, EIA, NASA FIRMS, and SIPRI for coarse context only.

## Rejected for Baseline UTS

- Polymarket
- Kalshi
- Dune

These sources are not appropriate for baseline UTS exposure scoring because they are not defensible public infrastructure evidence and may create misleading inference, privacy, licensing, or misuse risk.
