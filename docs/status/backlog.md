# Backlog

## Phase 01

- Closed as scoring-engine and fixture-validation only.
- Keep synthetic data quarantined under `data/samples/test_fixtures/`.
- Do not use synthetic data for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.

## Phase 02

- Use `configs/public_source_catalog.yaml` to select the first governed public-source adapter.
- Start with offline OpenStreetMap or Overture feature extraction from manifest-controlled local samples.
- Implement public-source city feature ingestion before point-radius expansion.
- Define source manifests with provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations.
- Add public-source sample handling under `data/public_samples/` after public-repo safety review.
- Keep personal data, protected sources, live city lookup, live APIs, and dynamic map UI deferred until explicitly approved.

## Phase 03

- Complete local file-backed OSM/Overture GeoJSON ingestion with mandatory manifest validation.
- Keep missing feature families as data gaps.
- Keep live fetching and point-radius scoring deferred.

## Phase 04

- Complete. Real public-source import workflow exists for externally downloaded OSM/Overture-style files.
- Source manifests require attribution, license, retrieval, redistribution, checksums, public-repo safety, and limitations.
- Live fetching remains disabled.

## Phase 05

- Complete. Added `data/public_samples/osm_portland_me_monument_square/` as the first license-reviewed real public geospatial sample.
- Preserve OpenStreetMap attribution and ODbL notes in sample manifests and derived outputs.
- Keep the sample explicitly small, incomplete, low-confidence, and unsuitable for city comparison or model calibration.
- Keep missing feature families as data gaps, not zero exposure.

## Phase 06

- Complete. Added coverage-aware scoring and confidence dampening for public geospatial samples.
- Preserve `raw_observed_score` while reporting `coverage_adjusted_score` / `final_score`.
- Damp final scores using feature-family coverage, source-family diversity, geographic scope limitations, manifest/checksum status, and data gaps.
- Keep RADR/fusion especially sensitive to sparse cross-source coverage.
- Keep missing source and feature families as uncertainty and data gaps, not low-exposure evidence.

## Phase 07

- Complete. Added file-backed GTFS static feed adapter for the `public_transit` source family.
- Keep GTFS loading local-only from directories or `.zip` files declared by a manifest.
- Defer real GTFS raw feed inclusion until feed-specific license, attribution, and redistribution terms are reviewed.
- Keep fixture GTFS data under `tests/fixtures/` as test-only, not model evidence.
- Treat missing GTFS files as validation errors and missing optional GTFS-derived evidence as data gaps.

## Phase 08

- Complete. Added explicit multi-source public sample composition with `sample_manifest.yaml` and per-source-family manifests under `sources/`.
- Single-source public samples remain backward compatible.
- Composition validates raw-file declarations per source, preserves import reports and provenance, and routes OSM/Overture and GTFS source families to file-backed adapters.
- Duplicate or conflicting feature names preserve source-specific observations and emit aggregation warnings.
- Source-family coverage improves when OSM/Overture and GTFS are both present, but missing families remain data gaps and RADR/fusion remains dampened without sufficient corroboration.
- Test-only multi-source fixtures live under `tests/fixtures/` and are not model evidence.

## Phase 09

- Complete. Added file-backed `city_open_data` adapter support for local municipal GeoJSON, CSV, and JSON files.
- Supported dataset types: traffic sensors, public camera metadata, public Wi-Fi assets, parking or toll assets, public facilities, civic infrastructure, and unknown public assets.
- City open data features are published metadata proxies only and do not imply active surveillance, feed access, operational status, telemetry, retention, or capability.
- Composition now supports `geospatial_basemap`, `public_transit`, and `city_open_data` source families.
- Personal-data-like fields are rejected and nonessential text fields are stripped from feature observations.
- Real municipal datasets remain blocked until license, redistribution, privacy, field, and public-repo safety review is complete.

## Phase 10

- Complete. Added H3 geospatial indexing for governed file-backed public sample observations.
- Assign coordinate-bearing OSM/Overture, GTFS stop, and city open data observations to H3 cells.
- Preserve source-level aggregates and missing-geometry records as non-spatial observations and data gaps.
- Use centroid approximation for polygon or line geometry until richer geometry handling is approved.
- Produce cell summaries with feature names, counts, source families, provenance references, data gaps, and limitations.
- Do not compute point-radius scores, cell-level UTS scores, map artifacts, dynamic UI, Bayesian models, factor graphs, or knowledge graph logic in this phase.

## Phase 11

- Complete. Added point-radius query and scoring over governed file-backed public sample observations.
- Select coordinate-bearing observations within a user-provided latitude, longitude, and radius.
- Use transparent haversine distance calculation.
- Preserve non-spatial observations as context only; do not use them to inflate local scores.
- Reuse coverage-aware UTS/VANGUARD scoring for selected local observations.
- Report source-family coverage, feature-family coverage, data gaps, limitations, provenance, and no coverage claim.
- Do not add live geocoding, live fetching, protected scraping, map UI, cell-level UTS scoring, Bayesian models, factor graphs, or knowledge graph logic.

## Phase 12

- Complete. Added H3 cell-level scoring over governed file-backed public sample observations.
- Score all H3 cells or one selected H3 cell from an existing spatial indexing result.
- Preserve raw observed scores while reporting coverage-adjusted final UTS vector scores.
- Include VANGUARD factor breakdowns, confidence, data gaps, limitations, provenance refs, source-family coverage, feature-family coverage, and `no_coverage_claim` per cell.
- Keep non-spatial observations as context only; do not use source-level aggregates or missing-geometry records to inflate local cell scores.
- Damp sparse cells and single-source cells.
- Keep RADR/fusion strongly dampened unless multiple source families are present in the cell.
- Do not add live fetching, protected scraping, map UI, Bayesian models, factor graphs, knowledge graph logic, personal data, or surveillance coverage claims.

## Phase 13

- Complete. Added route exposure scoring over governed file-backed public sample observations.
- Load local route JSON with route id/name and ordered coordinates.
- Validate coordinates, route length, H3 resolution, and route buffer radius.
- Sample route segments as straight lines; no live routing, geocoding, or map matching.
- Convert sampled route points to H3 cells and identify coordinate-bearing observations near the route buffer.
- Aggregate route scores with a max-by-vector rule over traversed or nearby scored H3 cells and preserve peak H3 cells.
- Include segment-level summaries, top contributing cells, top drivers, raw observed scores, final scores, confidence, data gaps, limitations, provenance refs, and `no_coverage_claim`.
- Preserve non-spatial observations as context only.
- Treat missing route observations, source families, and feature families as uncertainty, not low exposure.
- Do not add live fetching, protected scraping, map UI, Bayesian models, factor graphs, knowledge graph logic, personal data, or surveillance coverage claims.

## Later Phases

- Add map/reporting layers only after explicit scope approval and with public-safe examples.
- Add knowledge graph explanations.
- Add Bayesian or factor graph uncertainty after weighted scoring is validated.
- Add UI dashboard only after backend outputs stabilize.
