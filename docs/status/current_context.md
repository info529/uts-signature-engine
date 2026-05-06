# Current Context

Latest completed phase: `phase_13_route_exposure_scoring`

Current branch: `phase/13-route-exposure-scoring`

Phase 01 is complete as a scoring-engine and fixture-validation phase, not a real-data validation phase. Test fixtures are quarantined under `data/samples/test_fixtures/` and must not be treated as representative city data, model calibration data, demos, evidence claims, screenshots, validation, or city comparisons.

Phase 05 adds the first license-reviewed real public geospatial sample through the Phase 04 offline import workflow. The included sample is a tiny OpenStreetMap-derived GeoJSON extract for a neutral public area around Monument Square in Portland, Maine. It is public-sample file-backed, attribution-preserving, checksum-validated, and not representative of Portland or any broader city area.

Phase 06 adds coverage-aware scoring and confidence dampening for file-backed public geospatial samples. Public-sample scoring now preserves raw observed local intensity while reporting coverage-adjusted final vector scores. Tiny single-source OSM samples cannot produce saturated final UTS vector scores, and RADR/fusion is dampened further when cross-source coverage is sparse.

Phase 07 adds file-backed GTFS static feed support as the `public_transit` source family. GTFS can improve source-family coverage when a manifest-controlled local feed is present, but it remains schedule and stop structure only and does not imply complete UTS observability.

Phase 08 adds explicit multi-source public sample composition. A governed public sample can now contain a top-level `sample_manifest.yaml` plus separate `sources/<source_family>/source_manifest.yaml`, `raw/`, and `processed/` directories. Composition validates each source manifest, routes OSM/Overture and GTFS inputs to the correct file-backed adapter, preserves per-source provenance and import reports, aggregates duplicate feature observations with documented warnings, and reports source-family coverage, feature-family coverage, data gaps, and RADR/fusion dampening.

Phase 09 adds a file-backed `city_open_data` source family for local municipal GeoJSON, CSV, and JSON files. It supports traffic sensors, public camera metadata, public Wi-Fi assets, parking or toll assets, public facilities, civic infrastructure, and unknown public assets as public metadata coverage proxies only.

Current phase: `phase_13_route_exposure_scoring` is complete as a file-backed route public-sample scoring scaffold.

Phase 10 adds H3 cell assignment and cell-level feature summaries for file-backed public sample observations. It is spatial aggregation only. It does not implement point-radius scoring, map UI, Bayesian modeling, factor graphs, knowledge graph logic, live fetching, or real surveillance coverage claims.

Phase 11 adds point-radius queries over H3-indexed file-backed public sample observations. It filters coordinate-bearing local observations by latitude, longitude, and radius using haversine distance, aggregates selected observations into local scoring features, and reuses coverage-aware UTS/VANGUARD scoring. Non-spatial observations are preserved as context and do not inflate local scores.

Phase 12 adds H3 cell-level scoring over file-backed public sample observations. It groups coordinate-bearing local observations by H3 cell, computes bounded local feature summaries, and reports coverage-aware UTS/VANGUARD signatures with raw observed scores, final scores, confidence, data gaps, limitations, provenance, and `no_coverage_claim`. Non-spatial observations are context only and do not inflate cell scores. Sparse and single-source cells are dampened, and RADR/fusion remains strongly dampened unless multiple source families are present in the cell.

Phase 13 adds route exposure scoring over file-backed public sample observations. It loads local route JSON, validates ordered coordinates, samples straight route segments, converts route samples to H3 cells, identifies coordinate-bearing public-source observations within a route buffer, and aggregates traversed or nearby H3 cell scores into a route-level UTS/VANGUARD profile. Non-spatial observations are context only. Route scoring uses max-by-vector aggregation and preserves the peak H3 cell per vector.

Next recommended phase after Phase 13: plan knowledge graph explanations, map layer, or reporting work only after explicit scope approval. Do not add live lookups, live routing, live geocoding, map matching, dynamic map UI, Bayesian modeling, factor graphs, or knowledge graph logic without updated scope.

Do not add live API calls, live geocoding, live data fetching, web app UI, map UI, probabilistic modeling, Bayesian modeling, factor graph modeling, knowledge graph logic, personal data ingestion, or sensitive operational examples until phase scope and data governance are explicitly updated.

## 2026-05-04 Codex Runtime Loading Repair

Codex startup reported repo skill-loading warnings because all eight `.agents/skills/*/SKILL.md` files were missing YAML frontmatter delimited by `---`.

Codex startup also reported a `.codex/hooks.json` parsing warning because the hooks configuration used an older list-shaped structure instead of the current top-level `hooks` mapping with list-valued events.

Fix applied: each repo skill now has frontmatter with non-empty `name` and trigger-oriented `description`; `.codex/hooks.json` now uses the Codex hook structure with git-root-resolved hook script commands; repository contract tests now validate skill frontmatter and hook config shape.

Tests run: `python -m pytest tests/test_repo_contract.py` passed; `python -m ruff check .` passed; `python -m pytest` passed with 13 tests.

Codex should be restarted after this change so the runtime reloads repo skills and hook configuration without the previous startup warnings.

## 2026-05-04 Codex Runtime Verification Before Phase 01

Verification result: ready for Phase 01 after the current verification commit.

Checked files: `AGENTS.md`, `CODEX.md`, `docs/status/current_context.md`, `docs/status/phase_registry.yaml`, `docs/status/backlog.md`, `docs/concept/model_phasing_plan.md`, `docs/concept/vanguard_factor_model.md`, `docs/governance/safety_policy.md`, `docs/governance/public_repo_policy.md`, all `.agents/skills/*/SKILL.md` files, and `.codex/hooks.json`.

Skill load readiness: all repo skills have valid YAML frontmatter with non-empty `name` and `description`.

Hook config readiness: `.codex/hooks.json` parses correctly and uses the top-level `hooks` mapping with list-valued valid hook events: `PreToolUse`, `UserPromptSubmit`, and `Stop`.

Branch and remote status: current branch is `phase/00-repo-operating-system`; the worktree was clean before this verification update; `origin` points to the intended public repository `https://github.com/info529/uts-signature-engine.git`.

Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 13 tests.

At that verification point, Phase 01 had not yet been implemented. No live data fetching,
secrets, Claude-specific files, or Claude-specific references were added.

## 2026-05-04 Phase 01 City Baseline Start

Phase status update: `phase_00_repo_operating_system` is complete and `phase_01_city_baseline_signature` is active.

Objective: implement a transparent weighted city baseline signature using synthetic/public-safe feature profiles only. Outputs must include all six UTS vectors, all eight VANGUARD factor scores per vector, RADR/fusion computed from a documented cross-vector overlap rule, confidence, drivers, data gaps, and model run metadata.

Current branch: `phase/01-city-baseline-signature`.

Public-safety constraints: fixtures are synthetic and do not represent real surveillance coverage; no live data fetching, no personal data, no external API calls, no map UI, and no probabilistic, factor graph, or knowledge graph logic are in scope for Phase 01.

## 2026-05-04 Phase 01A Fixture Quarantine

Phase 01A corrected synthetic-data governance before public-source ingestion. The former city-like fixture profiles were moved to `data/samples/test_fixtures/city_feature_fixtures.json` and renamed to `test_fixture_baseline`, `test_fixture_transit_hub`, and `test_fixture_commercial_crossing`.

Fixture files and fixture outputs are explicitly marked test-only with `fixture_only`, `not_representative`, `data_status: test_fixture_only`, and `not_for_model_validation: true`. Fixture confidence is capped at `low-medium`.

Phase 01 is now closed as a scoring-engine and fixture-validation phase only. The next phase should prioritize public-source city feature ingestion before point-radius expansion.

## 2026-05-04 Public Source Catalog

Created a planning catalog for open/public sources that can support future UTS exposure modeling. The catalog is PPA-derived from the user-provided source-mining focus list and adjacent public-source equivalents; no local PPA checkout was found in `/workspaces`, and no PPA mission logic, scenario configs, proprietary labels, or narrative maneuver logic were copied.

Catalog outputs:

- `configs/public_source_catalog.yaml`
- `docs/concept/public_source_catalog.md`
- `docs/concept/feature_dictionary.md`
- `docs/status/public_source_backlog.md`

This work does not implement live fetching, does not ingest personal data, does not add API keys, and does not treat synthetic data as model evidence. Phase 02 remains pending; the recommended first adapter is an offline OpenStreetMap or Overture public-source feature reader with source-manifest validation.

## 2026-05-04 Phase 03 File-Backed OSM/Overture Adapter

Started Phase 03 to implement local file-backed public-source ingestion. Scope is limited to validating `source_manifest.yaml`, loading declared local OSM/Overture-style GeoJSON files, extracting coarse city-level features, and passing available features into the existing scoring engine.

No live fetching, Overpass calls, OSMnx downloads, Overture downloads, protected scraping, personal data ingestion, point-radius scoring, H3, dynamic map UI, Bayesian modeling, factor graphs, or knowledge graph logic are in scope.

The example sample under `data/public_samples/osm_overture_example/` is a public-sample format fixture only. Missing feature families are data gaps, not zero exposure.

## 2026-05-04 Phase 04 Real Public Source Import Workflow

Started Phase 04 to support real externally downloaded public OSM/Overture-style files without live fetching. Scope is limited to sample-directory initialization, mandatory source-manifest governance fields, attribution and license metadata, raw-file declaration checks, checksum computation and verification, and import reports.

The workflow does not download, scrape, geocode, or fetch live data. It does not add real city data in this phase. The existing OSM/Overture example remains a public-sample format fixture, not model evidence.

## 2026-05-05 Phase 05 First Real Public Geospatial Sample

Phase 05 validates the full offline real-data path using `data/public_samples/osm_portland_me_monument_square/`.

Source: OpenStreetMap data retrieved through a small manual Overpass API query outside application code, then transformed to GeoJSON with only coarse public tag keys retained.

Governance status: license and terms are documented as known ODbL, attribution is required and included, personal-data risk is low, public-repo inclusion is allowed, raw file checksum is declared, and redistribution notes are present.

Validation status: import-report and checksum commands pass; feature extraction runs; public-sample scoring returns `data_status: public_sample_file_backed`, source manifest metadata, checksum status, extracted features, UTS vector scores, VANGUARD factor breakdown, data gaps, low confidence, limitations, and provenance. Missing feature families remain data gaps, not zero exposure.

## 2026-05-05 Phase 06 Coverage-Aware Scoring

Phase 06 separates observed feature intensity from coverage-adjusted final UTS scoring for public samples.

The Portland OSM sample still exposes raw observed scores for transparency, but final vector scores are dampened by feature-family completeness, source-family diversity, geographic scope, and data gaps. A valid manifest and checksum now improve data integrity confidence without overriding analytic coverage limits.

Coverage metadata now includes observed and missing feature families, present and missing source families, geographic scope notes, coverage ratio, confidence cap, dampening factor, and dampening reason. Explanations state that high raw local density does not equal complete exposure, and missing data is uncertainty rather than low exposure evidence.

## 2026-05-05 Phase 07 GTFS Source Family Adapter

Phase 07 adds a file-backed GTFS static feed adapter for local directories and `.zip` files. The adapter validates required GTFS files, reads aggregate stop, route, trip, stop-time, and service-calendar structure, and emits public-safe feature observations.

No real GTFS raw feed was committed because feed license and redistribution terms vary by agency and require feed-specific review. A template directory exists under `data/public_samples/_TEMPLATE_gtfs_public_transit_sample/`, and tests use clearly labeled fixture-only GTFS data under `tests/fixtures/gtfs_minimal/`.

Public-sample extraction and scoring now detect GTFS source-family presence, report GTFS validation status, include GTFS-derived features, update source-family coverage, and preserve provenance. GTFS supports public transit schedule/context coverage only; it does not provide rider data, personal data, payment data, realtime movement, or surveillance coverage.

## 2026-05-06 Phase 08 Multi-Source Public Sample Composition

Phase 08 makes multi-source composition explicit and auditable before additional adapters, point-radius scoring, H3, or UI work. The new composition layer supports both legacy `single_source` public samples and a `multi_source` layout with per-source-family manifests under `sources/`.

The composition path validates raw-file declarations per source, builds per-source import reports, calls OSM/Overture or GTFS adapters by `source_family`, preserves source-specific observations, and emits aggregated scoring features with transparent rules. Missing source families remain data gaps. Duplicate or conflicting feature names are preserved in `source_feature_observations` and represented in scoring through documented aggregation warnings.

The new `uts-signature public-sample inspect --sample-path <path> --pretty` command reports layout type, detected source families, source manifests, import-report summaries, undeclared and missing raw files, public-repo/license safety status, and score readiness. Test-only multi-source fixtures live under `tests/fixtures/public_samples/` and are marked not for model validation.

## 2026-05-06 Phase 09 City Open Data Adapter

Phase 09 adds a local-only municipal open data adapter for manifest-governed GeoJSON, CSV, and JSON files. The adapter rejects personal-data-like fields, strips nonessential text fields from feature observations, preserves dataset type and provenance, and emits warnings that published municipal metadata does not imply operational status, access, telemetry, retention, recognition capability, or surveillance coverage.

Supported dataset types are `traffic_sensors`, `public_camera_metadata`, `public_wifi_assets`, `parking_or_toll_assets`, `public_facilities`, `civic_infrastructure`, and `unknown_public_assets`.

Multi-source public samples can now combine `geospatial_basemap`, `public_transit`, and `city_open_data`. The new `uts-signature sources validate-city-open-data --sample-path <path> --pretty` command reports local municipal dataset validation status without live fetching. Test-only municipal fixtures live under `tests/fixtures/` and are not model evidence. Real city datasets remain blocked until dataset-specific license, redistribution, privacy, field, and public-repo safety review is complete.

## 2026-05-06 Phase 10 H3 Geospatial Indexing

Phase 10 started and completed on `phase/10-h3-geospatial-indexing`.

Scope: assign coordinate-bearing file-backed public sample observations to H3 cells, preserve non-spatial observations when geometry is unavailable, and aggregate cell-level feature names, counts, source families, provenance references, data gaps, and limitations.

H3 indexing supports OSM/Overture-style GeoJSON features, GTFS stops with stop coordinates, and city open data GeoJSON/CSV/JSON records with coordinates. Polygon and line geometry use centroid approximation. H3 resolution is configurable and validated from 0 through 15.

Out of scope: point-radius scoring, map file generation, dynamic map UI, cell-level UTS scoring, Bayesian modeling, factor graphs, knowledge graph logic, live fetching, protected scraping, personal data, sensitive locations, and surveillance coverage claims.

## 2026-05-06 Phase 11 Point-Radius Public-Sample Query

Phase 11 started and completed on `phase/11-point-radius-public-sample-query`.

Scope: query already-imported, manifest-governed public samples by latitude, longitude, radius, and H3 resolution; select coordinate-bearing observations within radius; preserve non-spatial observations as context; aggregate selected local observations into scoring inputs; and run coverage-aware UTS/VANGUARD scoring.

Point-radius output includes query point, radius, sample layout type, source families present, nearby observation count, non-spatial context count, selected feature summary, all six UTS vectors, VANGUARD factor breakdowns, confidence, coverage assessment, source-family coverage, feature-family coverage, data gaps, limitations, provenance, and no coverage claim.

Out of scope: live data lookup, live geocoding, API fetching, protected scraping, personal data, non-public data, map UI, cell-level UTS scoring, Bayesian modeling, factor graphs, knowledge graph logic, surveillance coverage claims, operational status claims, and targeting workflows.

## 2026-05-06 Phase 12 H3 Cell-Level Public-Sample Scoring

Phase 12 started and completed on `phase/12-h3-cell-level-scoring`.

Scope: score all H3 cells or one selected H3 cell from an already-imported, manifest-governed public sample. Each cell score uses only coordinate-bearing observations assigned to that H3 cell. Source-level aggregates and missing-geometry records are preserved as non-spatial context and data gaps, not local scoring evidence.

Cell-score output includes sample layout type, H3 resolution, scored cell count, source-family coverage per cell, feature-family coverage per cell, all six UTS vectors, VANGUARD factor breakdowns, raw observed scores, coverage-adjusted final scores, confidence, data gaps, limitations, provenance refs, and `no_coverage_claim`.

Out of scope: live data lookup, live geocoding, API fetching, protected scraping, personal data, non-public data, dynamic map UI, Bayesian modeling, factor graphs, knowledge graph logic, surveillance coverage claims, operational status claims, and targeting workflows.

## 2026-05-06 Phase 13 Route Exposure Public-Sample Scoring

Phase 13 started and completed on `phase/13-route-exposure-scoring`.

Scope: score ordered coordinate routes against already-imported, manifest-governed public samples. Route input is a local JSON file with `route_id`, optional `route_name`, and at least two `lat`/`lon` points. Route segments are sampled as straight lines, converted to H3 cells, and compared with coordinate-bearing observations using transparent distance calculations and a configurable route buffer.

Route-score output includes route metadata, H3 resolution, buffer radius, traversed H3 cells, nearby observation count, non-spatial context count, source and feature families present, all six UTS vectors, VANGUARD factor breakdowns, raw observed scores, coverage-adjusted final scores, segment summaries, peak H3 cells, top contributing cells and drivers, confidence, data gaps, limitations, provenance refs, and `no_coverage_claim`.

Out of scope: live routing, live geocoding, API fetching, map matching, protected scraping, personal data, non-public data, dynamic map UI, Bayesian modeling, factor graphs, knowledge graph logic, surveillance coverage claims, operational status claims, and targeting workflows.
