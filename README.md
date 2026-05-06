# UTS Signature Engine

UTS Signature Engine is a public, defensive, analytic project for estimating a location-specific Ubiquitous Technical Surveillance exposure signature from public geospatial indicators, public infrastructure indicators, and documented public-source sample data.

The repository is public from the start. Every file, fixture, example, comment, and issue must be safe for public release. The project is for defensive exposure assessment, OPSEC awareness, analytic sensemaking, public-data research, educational modeling, and uncertainty-aware risk visualization. It must not provide exploit guidance, surveillance evasion guidance, collection tasking, bypass instructions, credential theft support, stalking support, individual targeting, personal-data ingestion in the MVP, or use of stolen, leaked, classified, proprietary, protected, or scraped protected data.

## UTS Signature

The eventual model will estimate six exposure vectors:

1. `visual_physical`
2. `electronic_signals`
3. `cyber_financial`
4. `travel`
5. `online_activity_services`
6. `radr_fusion`

## VANGUARD Factor Model

VANGUARD is the factor schema used to score and explain each vector:

1. Visibility
2. Activity Pattern
3. Networks / Infrastructure
4. Geospatial Context
5. User / Identity Data
6. Architecture / Fusion Maturity
7. Retention / Resolution
8. Devices / Artifacts

UTS vectors are exposure domains and final score outputs. VANGUARD factors are scoring and explanation dimensions applied across each vector. The current implementation supports a vector-by-factor scoring engine and test-only fixture scoring.

## Phase Plan

- Phase 00: repo operating system, safety boundaries, hooks, docs, skills, tests
- Phase 01: weighted scoring engine and fixture validation
- Phase 02: public-source catalog
- Phase 03: file-backed OSM/Overture public sample adapter
- Phase 04: real public-source import workflow
- Phase 05: first real public geospatial sample through the offline import workflow
- Phase 06: coverage-aware scoring and confidence dampening
- Phase 07: file-backed GTFS public transit source-family adapter
- Phase 08: multi-source public sample composition
- Phase 09: file-backed city open data source-family adapter
- Phase 10: H3 geospatial indexing scaffold
- Phase 11: point-radius signature
- Phase 12: H3 cell-level scoring
- Phase 13: route exposure scoring
- Phase 14: knowledge graph explanations
- Phase 15: Bayesian / factor graph uncertainty
- Phase 16: UI dashboard

Current status: `phase_13_route_exposure_scoring` is complete on the Phase 13 branch.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
uts-signature score --location "Washington, DC" --radius-m 1000
uts-signature city-score --fixture-profile test_fixture_baseline --pretty
uts-signature sources validate-manifest --path data/public_samples/osm_overture_example/source_manifest.yaml
uts-signature sources import-report --sample-path data/public_samples/osm_overture_example --pretty
uts-signature sources checksum --sample-path data/public_samples/osm_overture_example --pretty
uts-signature public-sample score --sample-path data/public_samples/osm_overture_example --pretty
uts-signature sources import-report --sample-path data/public_samples/osm_portland_me_monument_square --pretty
uts-signature public-sample score --sample-path data/public_samples/osm_portland_me_monument_square --pretty
uts-signature sources validate-gtfs --sample-path <manifest-controlled-gtfs-sample> --pretty
uts-signature sources validate-city-open-data --sample-path <manifest-controlled-city-open-data-sample> --pretty
uts-signature public-sample inspect --sample-path <single-or-multi-source-sample> --pretty
uts-signature public-sample spatial-index --sample-path <single-or-multi-source-sample> --h3-resolution 9 --pretty
uts-signature public-sample cell-score --sample-path <single-or-multi-source-sample> --h3-resolution 9 --pretty
uts-signature public-sample cell-score --sample-path <single-or-multi-source-sample> --h3-cell <cell_id> --pretty
uts-signature public-sample point-radius --sample-path <single-or-multi-source-sample> --lat 43.0 --lon -70.0 --radius-m 50 --h3-resolution 9 --pretty
uts-signature public-sample route-score --sample-path <single-or-multi-source-sample> --route-file <route.json> --h3-resolution 9 --buffer-radius-m 75 --pretty
```

The `city-score --fixture-profile` command is fixture mode only. It must not be used as a real city score, model calibration run, weight-tuning run, evidence claim, screenshot, validation result, or city comparison. Fixture outputs include `data_status: test_fixture_only` and `not_for_model_validation: true`.

The `public-sample` commands are local file-backed only. They validate a source manifest, load declared local raw files, extract coarse city-level features, and report missing feature families as data gaps. They do not perform live geocoding, live map calls, Overpass calls, OSMnx downloads, Overture downloads, protected scraping, or live data fetching.

Phase 04 adds import-governance commands for real externally downloaded public OSM/Overture-style files. Use `uts-signature sources init-sample --sample-id <id>` to create a governed sample directory, then complete the manifest, run an import report, compute checksums, and add checksum declarations before feature extraction or scoring. These commands do not fetch live data and do not modify raw files after creation.

Phase 05 adds `data/public_samples/osm_portland_me_monument_square/`, the first real public geospatial sample. It is a tiny OpenStreetMap-derived GeoJSON extract for a neutral public area around Monument Square in Portland, Maine. The sample includes ODbL attribution, source/terms URLs, retrieval metadata, transformation notes, raw-file checksum coverage, limitations, and redistribution notes. It proves the offline path from public source manifest to checksum validation, feature extraction, scoring, and provenance-preserving output. It is not representative city evidence and does not describe actual observation coverage.

Phase 06 separates observed feature intensity from final UTS scoring. Public-sample outputs now include `raw_observed_score`, `coverage_adjusted_score`, `final_score`, `dampening_factor`, `dampening_reason`, coverage assessment, source-family coverage, and feature-family coverage. A tiny single-source OSM sample can show high local density, but final vector scores are dampened by incomplete source-family coverage, missing feature families, geographic scope limitations, and data gaps. RADR/fusion is dampened further when cross-source corroboration is sparse.

Phase 07 adds a file-backed GTFS static feed adapter for the `public_transit` source family. GTFS samples can be loaded only from local directories or `.zip` files governed by a valid source manifest; the adapter does not fetch feeds. GTFS contributes aggregate stop, route, trip, service-calendar, and transfer-proxy features for travel and public transit coverage. It does not ingest rider data, account data, payment data, device data, realtime vehicle positions, or personal data.

Phase 08 adds explicit multi-source public sample composition. The legacy single-source layout remains supported:

```text
data/public_samples/<sample_id>/
  source_manifest.yaml
  raw/
  processed/
```

A multi-source sample uses a top-level `sample_manifest.yaml` plus one governed manifest per source family:

```text
data/public_samples/<sample_id>/
  sample_manifest.yaml
  sources/
    osm_overture/
      source_manifest.yaml
      raw/
      processed/
    gtfs/
      source_manifest.yaml
      raw/
      processed/
    city_open_data/
      source_manifest.yaml
      raw/
      processed/
  processed/
```

Composition validates each source-family manifest, rejects undeclared raw files per source, routes OSM/Overture and GTFS files to the matching adapter, preserves per-source provenance and import reports, and emits source-specific observations alongside aggregated scoring features. Counts are summed only for compatible count-like observations, indicators use max, densities remain source-specific unless a compatible area denominator is available, and conflicts produce aggregation warnings. Missing source families are data gaps, not zero exposure. RADR/fusion remains dampened unless multiple source families provide corroborating evidence.

Phase 09 adds a file-backed `city_open_data` adapter for local municipal GeoJSON, CSV, and JSON files governed by manifests. Supported dataset types include `traffic_sensors`, `public_camera_metadata`, `public_wifi_assets`, `parking_or_toll_assets`, `public_facilities`, `civic_infrastructure`, and `unknown_public_assets`. These records are public metadata coverage proxies only. Public camera metadata does not mean camera access, feed access, operational status, recognition capability, telemetry, retention, or surveillance coverage. Personal-data-like fields are rejected, and nonessential text fields are stripped from feature observations.

Phase 10 adds H3 spatial indexing for file-backed public samples. Coordinate-bearing OSM/Overture, GTFS stop, and city open data observations are assigned to H3 cells at a configured resolution, while source-level aggregates and records without usable geometry are preserved as non-spatial observations. Polygon and line geometry are assigned by centroid approximation for now. Cell summaries list feature names, feature counts, source families present, provenance references, data gaps, and limitations. H3 indexing is spatial aggregation of public-source observations only; it is not surveillance coverage, does not produce map files, and does not compute cell-level UTS scores.

Optional metadata can be included with `public-sample extract-features --include-spatial-index --h3-resolution 9` and `public-sample score --include-spatial-summary --h3-resolution 9`. These outputs do not replace city-level scoring.

Phase 11 adds point-radius public-sample queries. The command filters coordinate-bearing observations from an already-imported, manifest-governed public sample by a user-provided latitude, longitude, and radius. It uses a transparent haversine distance calculation, builds a local feature set only from observations inside the radius, and runs the existing coverage-aware UTS/VANGUARD scoring path. Non-spatial aggregate observations are preserved as context but do not inflate local point-radius scores. Missing observations, source families, or feature families remain uncertainty and data gaps, not evidence of low exposure. No live data lookup, live geocoding, map UI, cell-level UTS scoring, Bayesian modeling, factor graphs, or knowledge graph logic is performed.

Phase 12 adds H3 cell-level scoring for file-backed public samples. The command groups coordinate-bearing observations by H3 cell, converts each cell into bounded local feature summaries, and reports all six UTS vectors with VANGUARD factor breakdowns, raw observed scores, coverage-adjusted final scores, confidence, source-family coverage, feature-family coverage, data gaps, provenance, limitations, and `no_coverage_claim`. Single-source and sparse cells are dampened. RADR/fusion remains strongly dampened unless multiple source families are present in the cell. Non-spatial observations are preserved as context only and do not inflate cell scores. This is not a map UI and not evidence of actual surveillance coverage.

Phase 13 adds route exposure scoring over file-backed public samples. A route is a local JSON file:

```json
{
  "route_id": "test_route_001",
  "route_name": "Example route",
  "points": [
    {"lat": 43.0, "lon": -70.0},
    {"lat": 43.0005, "lon": -70.0005}
  ]
}
```

The route scorer validates ordered coordinates, samples straight route segments, converts samples to H3 cells, identifies coordinate-bearing public-source observations within a configurable route buffer, and reports route-level and segment-level UTS/VANGUARD summaries. Route aggregation uses `max_traversed_cell_score_by_vector`: for each UTS vector, the route final score is the maximum coverage-adjusted final score among traversed or nearby scored H3 cells, and the peak H3 cell is preserved. Non-spatial observations remain context only. No live routing, geocoding, map matching, dynamic map UI, Bayesian modeling, factor graphs, or knowledge graph logic is performed.

## Codex-Only Workflow

`AGENTS.md` is the main Codex project instruction file. This repository is designed for Codex CLI and Codex app workflows only. Do not add Claude-specific files, agent configs, commands, or references.

Before meaningful work, Codex should read the project memory and governance files listed in `AGENTS.md`. Every meaningful task must append an entry to `CODEX.md`.

## Limitations

Test fixtures under `data/samples/test_fixtures/` are synthetic, fixture-only, and not representative of any real city or real surveillance environment. Synthetic data must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons. Real examples must come from public-source data with provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations.

The example under `data/public_samples/osm_overture_example/` is a public-sample format fixture. It is hand-curated and illustrative, not a real city extract or model evidence.

The real sample under `data/public_samples/osm_portland_me_monument_square/` is also intentionally small and incomplete. Valid provenance and checksums do not make it representative, complete, high-confidence, or suitable for city comparisons. Missing feature families remain explicit data gaps.

Observed feature intensity is not the same as final exposure. Missing public-source families and feature families are treated as uncertainty and data gaps, not evidence of low exposure. Coverage dampening prevents false precision and score saturation from small file-backed public samples.

GTFS improves source-family coverage when combined with OSM or Overture-style data, but it still does not imply complete observability. Any committed real GTFS feed requires feed-specific license or terms review, attribution, manifest declarations, checksums, and redistribution notes.

Multi-source corroboration improves coverage accounting because independent governed source families can support different feature families. It does not imply complete observability, real surveillance coverage, or high confidence by itself.

Real municipal open datasets require per-dataset license, redistribution, privacy, and field review before raw data can be committed. Test city-open-data fixtures remain under `tests/fixtures/` and are not model evidence.

H3 cell summaries, H3 cell scores, point-radius signatures, and route scores reflect only public-source feature observations that include coordinates in governed local files. Missing geometry is a data gap, not a zero. Centroid-based polygon handling and route segment sampling are approximate. Cell, point-radius, and route scores estimate local public-source feature exposure only; they are not surveillance coverage, complete observability, or claims about actual system operation. Missing data means uncertainty, not low exposure. Map layers, route visualization, dynamic UI, Bayesian modeling, factor graphs, and knowledge graph logic remain deferred.
