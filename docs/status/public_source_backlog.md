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

- Add source-manifest fields for attribution, source license, source terms, downloader, retrieval tool, retrieval query or area, checksums, public-repo inclusion, redistribution notes, and derived-output license notes.
- Add import reports that identify declared files, undeclared files, missing files, checksum status, source status, and public-repo safety status.
- Add a copyable public geospatial sample template without real city data.
- Keep live fetching disabled.
- Next public-source work should onboard one license-reviewed real public sample or implement a city open data adapter with equivalent manifest validation.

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
