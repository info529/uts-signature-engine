# CODEX Project Ledger

This file is append-only. Do not rewrite prior entries except to fix formatting in the same active task before commit.

## Required Entry Template

```text
Date:
Agent / subagent:
Task:
Files changed:
Tests run:
Decisions made:
Risks / gaps:
Next step:
```

## 2026-05-03

Date: 2026-05-03
Agent / subagent: Codex
Task: Created phase 00 repository operating system for the public UTS Signature Engine.
Files changed: Created project docs, Codex instructions, hooks, subagent role docs, repo skills, configs, synthetic fixtures, placeholder Python package, tests, GitHub templates, CI, Dependabot, and Apache-2.0 license.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 11 tests; `python -m uts_signature.cli score --location "Washington, DC" --radius-m 1000` returned placeholder JSON.
Decisions made: Set `phase_00_repo_operating_system` active; confirmed the repository is public from start; selected Apache-2.0; defined UTS vectors as exposure output domains; defined VANGUARD as the factor schema applied across every vector; kept implementation to placeholder scoring only.
Risks / gaps: No live data ingestion, no probabilistic modeling, no H3 layer, no UI, and no real data are implemented in phase 00. Hook behavior is conservative and must be explicitly enabled by future Codex users.
Next step: Start phase 01 by implementing a transparent weighted city baseline signature using synthetic and approved public city-profile inputs.

## 2026-05-03 Remote Setup Note

Date: 2026-05-03
Agent / subagent: Codex
Task: Attempted to create requested public GitHub repository `info529/uts-signature-engine` and pushed the phase 00 branch where permissions allowed.
Files changed: `CODEX.md`
Tests run: Not rerun for this ledger-only update. Prior phase 00 verification passed with `python -m ruff check .` and `python -m pytest`.
Decisions made: The requested repository name without trailing dash could not be created because GitHub returned `Resource not accessible by integration` for repository creation. The committed branch was pushed to the existing public remote `https://github.com/info529/uts-signature-engine-`.
Risks / gaps: The public GitHub repository currently available from this environment has a trailing dash in its name. Creating or renaming to `uts-signature-engine` requires GitHub permissions not available to the current token.
Next step: Create or rename the GitHub repository to `info529/uts-signature-engine`, then push `phase/00-repo-operating-system` there.

## 2026-05-04

Date: 2026-05-04
Agent / subagent: Codex
Task: Repaired Codex runtime loading issues for repo-specific skills and hooks without implementing Phase 01 model features.
Files changed: `.agents/skills/*/SKILL.md`, `.codex/hooks.json`, `tests/test_repo_contract.py`, `docs/status/current_context.md`, `CODEX.md`
Tests run: `python -m pytest tests/test_repo_contract.py` passed; `python -m ruff check .` passed; `python -m pytest` passed with 13 tests.
Decisions made: Preserved existing skill bodies and added Codex YAML frontmatter using folder names as skill names; rewrote hooks to the top-level `hooks` event mapping with git-root-resolved script paths; added repository contract tests for skill frontmatter and hook JSON shape.
Risks / gaps: Codex runtime loading should be rechecked by restarting Codex after the commit; hooks still require the Codex hooks feature/trust configuration in the local runtime.
Next step: Restart Codex so repo skills and hooks are reloaded from the repaired configuration.

## 2026-05-04 Runtime Verification

Date: 2026-05-04
Agent / subagent: Codex
Task: Verified repaired Codex runtime setup before Phase 01 without implementing Phase 01 features.
Files changed: `docs/status/current_context.md`, `CODEX.md`
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 13 tests.
Decisions made: Confirmed all repo skills have valid YAML frontmatter; confirmed `.codex/hooks.json` parses and uses valid list-valued hook events; confirmed branch `phase/00-repo-operating-system`; confirmed `origin` points to public repo `https://github.com/info529/uts-signature-engine.git`.
Risks / gaps: Branch was already ahead of `origin/phase/00-repo-operating-system` by one commit before this verification; local runtime should still be restarted by users who need startup-time skill and hook reload confirmation.
Next step: Begin Phase 01 only after this verification commit is accepted.

## 2026-05-04 Phase 01 City Baseline

Date: 2026-05-04
Agent / subagent: Codex orchestrator with simulated model_engineer, qa_reviewer, safety_reviewer, and docs_ledger roles
Task: Started Phase 01 and implemented the synthetic/public-safe city baseline UTS signature MVP.
Files changed: `src/uts_signature/schemas.py`, `src/uts_signature/scoring.py`, `src/uts_signature/confidence.py`, `src/uts_signature/explanations.py`, `src/uts_signature/cli.py`, `configs/scoring_weights.yaml`, `data/samples/synthetic_city_features.json`, tests, concept docs, status docs, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 21 tests; `python -m uts_signature.cli city-score --city-profile baseline_metro --pretty` returned JSON.
Decisions made: Marked Phase 00 complete and Phase 01 active; kept scoring deterministic and weighted; computed RADR/fusion through a transparent cross-vector overlap rule; used synthetic fixtures only; kept live data lookup, map UI, probabilistic modeling, factor graphs, and knowledge graph logic out of scope.
Risks / gaps: Synthetic city profiles are useful for model validation but do not represent real surveillance coverage; Phase 02 still needs point-radius schema and synthetic fixtures.
Next step: Commit Phase 01 changes and prepare Phase 02 point-radius planning.

## 2026-05-04 Phase 01A Fixture Quarantine

Date: 2026-05-04
Agent / subagent: Codex orchestrator with simulated model_engineer, geo_data_engineer, qa_reviewer, safety_reviewer, and docs_ledger roles
Task: Quarantined Phase 01 synthetic data as test-only fixtures and corrected data-governance language before public-source ingestion.
Files changed: Fixture data path and profile names, scoring schemas and metadata, confidence cap logic, CLI fixture option, public-sample placeholders, tests, concept docs, governance docs, status docs, phase registry, README, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 24 tests.
Decisions made: Moved synthetic fixture data to `data/samples/test_fixtures/city_feature_fixtures.json`; renamed fixture profiles with `test_fixture_` prefixes; added `fixture_only`, `not_representative`, `data_status`, and `not_for_model_validation` markers; capped fixture confidence at `low-medium`; closed Phase 01 as scoring-engine and fixture-validation only; made public-source city ingestion the next pending phase.
Risks / gaps: No real public-source city ingestion is implemented yet; scoring weights remain transparent engineering defaults and are not calibrated from synthetic data.
Next step: Begin `phase_02_public_source_city_ingestion` planning without adding personal data, protected sources, or live API dependencies.

## 2026-05-04 Public Source Catalog

Date: 2026-05-04
Agent / subagent: Codex orchestrator with simulated model_engineer, geo_data_engineer, qa_reviewer, safety_reviewer, and docs_ledger roles
Task: Created a PPA-derived open/public source catalog for future UTS public-source city ingestion.
Files changed: `configs/public_source_catalog.yaml`, `docs/concept/public_source_catalog.md`, `docs/concept/feature_dictionary.md`, `docs/status/public_source_backlog.md`, status docs, tests, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 29 tests.
Decisions made: Used the user-provided PPA source-mining focus list and adjacent public-source equivalents because no local PPA checkout was found in `/workspaces`; did not copy PPA mission logic, scenario configs, proprietary labels, or narrative maneuver logic; kept all sources non-mandatory and live fetching disabled; prioritized OSM, Overture, city open data, FCC broadband, GTFS, OpenSky, and public port/trade datasets for review.
Risks / gaps: Source terms and licenses still require per-source review before ingestion; no adapters or real public data ingestion are implemented.
Next step: Implement the first offline public-source adapter contract after approval, starting with OSM or Overture local sample handling.

## 2026-05-04 Phase 03 File-Backed OSM/Overture Adapter

Date: 2026-05-04
Agent / subagent: Codex orchestrator with simulated geo_data_engineer, model_engineer, safety_reviewer, qa_reviewer, and docs_ledger roles
Task: Started Phase 03 and implemented local file-backed OSM/Overture-style public-sample ingestion with mandatory source-manifest validation.
Files changed: `src/uts_signature/sources/*`, `src/uts_signature/public_city_signature.py`, `src/uts_signature/feature_engineering.py`, `src/uts_signature/scoring.py`, `src/uts_signature/cli.py`, `data/public_samples/*`, tests, docs, phase status, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 42 tests; `python -m uts_signature.cli sources validate-manifest --path data/public_samples/osm_overture_example/source_manifest.yaml --pretty` returned valid JSON; `python -m uts_signature.cli public-sample score --sample-path data/public_samples/osm_overture_example --pretty` returned file-backed scoring JSON.
Decisions made: Kept ingestion offline and file-backed only; required manifest validation before loading raw files; rejected unsafe, high personal-data-risk, synthetic-test-fixture, unknown-license, and undeclared-file samples; treated missing feature families as data gaps; preserved provenance and `not_live_fetched` metadata in outputs.
Risks / gaps: The included OSM/Overture sample is a public-sample format fixture, not real city evidence; live fetching, Parquet loading, point-radius scoring, H3, and city open data adapters remain deferred.
Next step: Commit Phase 03 and plan either live-disabled OSM/Overpass export workflow documentation or a city open data adapter with manifest validation.

## 2026-05-04 Phase 04 Real Public Source Import Workflow

Date: 2026-05-04
Agent / subagent: Codex orchestrator with simulated geo_data_engineer, model_engineer, safety_reviewer, qa_reviewer, and docs_ledger roles
Task: Started Phase 04 and implemented the offline real public-source OSM/Overture import workflow with manifest, attribution, license, and checksum controls.
Files changed: `src/uts_signature/sources/import_workflow.py`, `src/uts_signature/sources/checksums.py`, `src/uts_signature/sources/provenance.py`, manifest and sample loading modules, CLI, public city scoring provenance, public sample templates/manifests, tests, README, concept docs, governance docs, status docs, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 51 tests; import-report, checksum, and public-sample scoring CLI commands returned JSON without live fetching.
Decisions made: Kept Phase 04 offline and file-backed only; added required manifest fields for attribution, license, retrieval, redistribution, checksums, and public-repo inclusion; rejected high personal-data risk, non-public-safe manifests, synthetic test fixture source types, unknown license status, undeclared raw files, and checksum mismatches; added a copyable public geospatial sample template without real city data.
Risks / gaps: The included OSM/Overture example remains a public-sample format fixture, not model evidence or a real city extract. No live fetching, point-radius scoring, H3, dynamic map UI, Bayesian modeling, factor graphs, or knowledge graph logic is implemented.
Next step: Add a first license-reviewed real public sample through the Phase 04 import workflow or implement a city open data adapter with equivalent manifest, attribution, and checksum controls.

## 2026-05-05 Phase 05 First Real Public Geospatial Sample

Date: 2026-05-05
Agent / subagent: Codex
Task: Started and completed Phase 05 by adding the first license-reviewed real public geospatial sample through the Phase 04 offline import workflow.
Files changed: `.gitignore`, `data/public_samples/osm_portland_me_monument_square/*`, `src/uts_signature/public_city_signature.py`, `tests/test_real_public_sample.py`, `tests/test_repo_contract.py`, `README.md`, `docs/concept/model_phasing_plan.md`, `docs/governance/data_limitations.md`, `docs/status/backlog.md`, `docs/status/current_context.md`, `docs/status/phase_registry.yaml`, `docs/status/public_source_backlog.md`, and `CODEX.md`.
Tests run: `uts-signature sources import-report --sample-path data/public_samples/osm_portland_me_monument_square --pretty` passed; `uts-signature sources checksum --sample-path data/public_samples/osm_portland_me_monument_square --pretty` passed; `uts-signature public-sample extract-features --sample-path data/public_samples/osm_portland_me_monument_square --pretty` passed; `uts-signature public-sample score --sample-path data/public_samples/osm_portland_me_monument_square --pretty` passed; `python -m ruff check .` passed; `python -m pytest` passed with 56 tests.
Decisions made: Selected a tiny OpenStreetMap-derived Monument Square, Portland, Maine sample because OSM licensing and attribution are clear, the area is neutral and public, and a manual Overpass query outside application code can produce a small non-sensitive GeoJSON extract. Retained only coarse public tag keys needed by the adapter; dropped names, addresses, contact fields, contributor metadata, timestamps, versions, user IDs, and changeset metadata. Added checksum status and a top-level VANGUARD factor breakdown to public-sample scoring output.
Risks / gaps: The sample is intentionally small, incomplete, low-confidence, and not representative of Portland or any broader city area. OSM coverage and tags may be stale or uneven. Missing feature families remain data gaps. No live fetching, point-radius scoring, H3, map UI, Bayesian modeling, factor graphs, knowledge graph logic, personal data ingestion, or real-world system coverage claims were added.
Next step: Plan Phase 06 point-radius scope only after explicit approval and with the same public-source governance constraints.

## 2026-05-05 Phase 06 Coverage-Aware Scoring

Date: 2026-05-05
Agent / subagent: Codex
Task: Started and completed Phase 06 by adding coverage-aware score dampening and confidence caps for file-backed public geospatial samples.
Files changed: `src/uts_signature/schemas.py`, `src/uts_signature/scoring.py`, `src/uts_signature/confidence.py`, `src/uts_signature/public_city_signature.py`, `tests/test_real_public_sample.py`, `tests/test_public_sample_ingestion.py`, `tests/test_repo_contract.py`, `README.md`, concept docs, governance docs, status docs, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 60 tests; `uts-signature public-sample score --sample-path data/public_samples/osm_portland_me_monument_square --pretty` returned raw observed scores, coverage-adjusted final scores, coverage metadata, source-family coverage, feature-family coverage, confidence assessment, provenance, and data gaps.
Decisions made: Preserved raw observed weighted scores for transparency while using coverage-adjusted scores as final public-sample vector scores. Added coverage schemas for source families, feature families, coverage assessment, dampening metadata, and coverage-adjusted vector scores. Capped public-sample confidence by coverage rather than allowing manifest/checksum validity to imply analytic completeness. Added extra RADR/fusion dampening for sparse cross-source evidence.
Risks / gaps: Coverage factors are transparent engineering defaults, not calibrated empirical weights. The Portland OSM sample remains tiny, single-source, and low-confidence. No live fetching, point-radius scoring, H3, map UI, Bayesian modeling, factor graphs, knowledge graph logic, personal data ingestion, or real-world system coverage claims were added.
Next step: Plan Phase 07 point-radius scope only after explicit approval, using coverage-aware scoring semantics from Phase 06.

## 2026-05-05 Phase 07 GTFS Source Family Adapter

Date: 2026-05-05
Agent / subagent: Codex
Task: Started and completed Phase 07 by adding a file-backed GTFS public transit source-family adapter and integrating it with public-sample extraction, scoring, coverage, CLI validation, and provenance.
Files changed: `src/uts_signature/sources/gtfs_adapter.py`, `src/uts_signature/feature_engineering.py`, `src/uts_signature/public_city_signature.py`, `src/uts_signature/cli.py`, GTFS test fixtures, `tests/test_gtfs_adapter.py`, public-source catalog tests, GTFS template sample directory, README, concept docs, governance docs, status docs, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 68 tests; a local multi-source fixture smoke check returned GTFS features, `source_families_present` of `geospatial_basemap` and `public_transit`, source-family coverage ratio `0.4`, and valid local GTFS status without network calls.
Decisions made: Deferred committing a real GTFS feed because feed licenses and redistribution terms vary by agency and require feed-specific review. Added only a GTFS public-sample template under `data/public_samples/` and fixture-only GTFS data under `tests/fixtures/`. GTFS extraction is aggregate-only and maps stops, routes, trips, service calendars, transfer proxies, and feed completeness to public transit coverage features.
Risks / gaps: GTFS fixture data is synthetic test-only and not model evidence. No real GTFS source-family sample is included until license, attribution, redistribution, checksum, and public-repo safety review are complete. No live fetching, scraping, rider data, payment data, device data, personal data, point-radius scoring, H3, map UI, Bayesian modeling, factor graphs, knowledge graph logic, or real-world system coverage claims were added.
Next step: Review a real GTFS feed license and attribution terms before adding a public GTFS sample, or plan Phase 08 point-radius scope only after explicit approval.

## 2026-05-06 Phase 08 Multi-Source Public Sample Composition

Date: 2026-05-06
Agent / subagent: Codex
Task: Started and completed Phase 08 by adding explicit governed multi-source public sample composition for OSM/Overture and GTFS source-family manifests.
Files changed: `src/uts_signature/sources/composition.py`, public-sample scoring and CLI integration, recursive raw-file validation, multi-source test fixtures, tests, README, concept docs, governance docs, guide docs, status docs, phase registry, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; focused pytest for composition, public-sample ingestion, GTFS, and real public sample tests passed; full `python -m pytest` passed with 78 tests.
Decisions made: Kept legacy single-source public samples backward compatible while adding a top-level `sample_manifest.yaml` and per-source-family `sources/<family>/source_manifest.yaml` layout for multi-source samples. Preserved source-specific observations and per-source import reports before creating bounded aggregated scoring features. Used transparent aggregation rules only: compatible count-like values sum with caps, indicators use max, densities remain source-specific unless denominators are compatible, and conflicts produce warnings. Kept RADR/fusion coverage-dampened unless source-family diversity is sufficient.
Risks / gaps: Multi-source composition improves auditability and source-family coverage but does not imply complete observability, representative city coverage, high confidence, or real surveillance coverage. The multi-source fixture is test-only under `tests/fixtures/` and is not model evidence. Real GTFS raw feeds remain blocked until feed-specific license, attribution, checksum, redistribution, and public-repo safety review are complete. No live fetching, personal data, point-radius scoring, H3, map UI, Bayesian modeling, factor graphs, or knowledge graph logic was added.
Next step: Plan Phase 09 point-radius scope only after explicit approval, using the Phase 08 composition and coverage semantics.

## 2026-05-06 Phase 09 City Open Data Source Family Adapter

Date: 2026-05-06
Agent / subagent: Codex
Task: Started and completed Phase 09 by adding a file-backed municipal open data source-family adapter skeleton integrated with multi-source public sample composition.
Files changed: `src/uts_signature/sources/city_open_data_adapter.py`, composition routing, feature extraction, public-sample scoring output, CLI validation, public source catalog config, city-open-data test fixtures, tests, README, concept docs, governance docs, guide docs, status docs, phase registry, and `CODEX.md`.
Tests run: `python -m ruff check .` passed; `python -m pytest` passed with 95 tests.
Decisions made: Added `city_open_data` as a third composed source family alongside `geospatial_basemap` and `public_transit`. Supported local GeoJSON, CSV, and JSON only, with manifest-controlled `dataset_type` values for traffic sensors, public camera metadata, public Wi-Fi assets, parking or toll assets, public facilities, civic infrastructure, and unknown public assets. Rejected personal-data-like fields and stripped nonessential text fields before feature observation. Preserved provenance, dataset type, validation warnings, source-family coverage, and data gaps.
Risks / gaps: City open data observations are public metadata coverage proxies only and do not imply camera/feed access, operational status, telemetry, retention, recognition capability, complete observability, or real surveillance coverage. No real municipal datasets were committed; fixtures remain test-only under `tests/fixtures/` and are not model evidence. Real city datasets still require dataset-specific license, redistribution, privacy, field, checksum, attribution, and public-repo safety review. No live fetching, scraping, secrets, personal data, point-radius scoring, H3, map UI, Bayesian modeling, factor graphs, or knowledge graph logic was added.
Next step: Plan Phase 10 point-radius scope only after explicit approval, using governed file-backed source-family coverage semantics.

## 2026-05-06 Phase 10 H3 Geospatial Indexing

Date: 2026-05-06
Agent / subagent: Codex
Task: Started and completed Phase 10 by adding H3 geospatial indexing scaffolding for file-backed public sample feature observations.
Files changed: `src/uts_signature/h3_grid.py`, `src/uts_signature/spatial_indexing.py`, `src/uts_signature/schemas.py`, `src/uts_signature/cli.py`, `tests/test_spatial_indexing.py`, `tests/test_repo_contract.py`, README, concept docs, governance docs, status docs, phase registry, and `CODEX.md`.
Tests run: `python -m pytest tests/test_spatial_indexing.py` passed with 7 tests; `python -m ruff check .` passed; `python -m pytest` passed with 102 tests; `python -m uts_signature.cli public-sample spatial-index --sample-path tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture --h3-resolution 9 --pretty` returned 10 indexed observations, 12 non-spatial observations, and 2 H3 cells.
Decisions made: Implemented H3 as spatial aggregation only, with resolution validation from 0 through 15. Assigned coordinate-bearing OSM/Overture, GTFS stop, and city_open_data observations to cells. Preserved source-level aggregates and missing-geometry records as non-spatial observations. Used centroid approximation for polygon and line geometry. Added optional spatial metadata to extract-features and score output without replacing city-level scoring.
Risks / gaps: Cell summaries are public-source feature aggregation only and do not claim surveillance coverage, operational status, complete observability, or cell-level UTS scores. Point-radius scoring, map file generation, dynamic map UI, Bayesian modeling, factor graphs, and knowledge graph logic remain deferred.
Next step: Plan Phase 11 point-radius analysis only after explicit scope approval, using H3 outputs as optional spatial context and preserving public-source governance constraints.

## 2026-05-06 Phase 11 Point-Radius Public-Sample Query

Date: 2026-05-06
Agent / subagent: Codex
Task: Started and completed Phase 11 by adding file-backed point-radius query and coverage-aware UTS scoring over H3-indexed public sample observations.
Files changed: `src/uts_signature/point_radius.py`, `src/uts_signature/schemas.py`, `src/uts_signature/cli.py`, `tests/test_point_radius.py`, `tests/test_repo_contract.py`, README, concept docs, governance docs, status docs, phase registry, and `CODEX.md`.
Tests run: `python -m pytest tests/test_point_radius.py` passed with 8 tests; `python -m ruff check .` passed; `python -m pytest` passed with 110 tests; `python -m uts_signature.cli public-sample point-radius --sample-path tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture --lat 43.0 --lon -70.0 --radius-m 50 --h3-resolution 9 --pretty` returned 5 nearby observations, 12 non-spatial context observations, selected features across 3 source families, all six UTS vectors, coverage adjustment, data gaps, provenance, and no coverage claim.
Decisions made: Point-radius scoring runs only against already-imported, manifest-governed local public samples. Coordinate-bearing observations are selected with transparent haversine distance. Non-spatial aggregates are preserved as context but excluded from local scoring. Selected observations are aggregated into bounded local scoring features and passed through the existing coverage-aware UTS/VANGUARD scoring path.
Risks / gaps: Point-radius outputs estimate local public-source feature exposure only. Missing observations, source families, and feature families are uncertainty, not low exposure evidence. No live geocoding, live fetching, protected scraping, map UI, cell-level UTS scoring, Bayesian modeling, factor graphs, knowledge graph logic, personal data, or surveillance coverage claims were added.
Next step: Plan any map/reporting or graph work only after explicit scope approval and with the same public-source governance constraints.

## 2026-05-06 Phase 12 H3 Cell-Level Public-Sample Scoring

Date: 2026-05-06
Agent / subagent: Codex
Task: Started and completed Phase 12 by adding H3 cell-level coverage-aware UTS/VANGUARD scoring over file-backed public sample observations.
Files changed: `src/uts_signature/cell_scoring.py`, `src/uts_signature/schemas.py`, `src/uts_signature/cli.py`, `tests/test_cell_scoring.py`, `tests/test_repo_contract.py`, README, concept docs, governance docs, status docs, phase registry, public source backlog, model phasing plan, and `CODEX.md`.
Tests run: `python -m pytest tests/test_cell_scoring.py` passed with 10 tests; `python -m ruff check .` passed; `python -m pytest` passed with 120 tests; `python -m uts_signature.cli public-sample cell-score --sample-path tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture --h3-resolution 9 --pretty` returned 2 scored H3 cells, cell-local source and feature coverage, raw observed scores, final scores, data gaps, provenance, and no coverage claim.
Decisions made: Reused the existing H3 spatial indexing and coverage-aware scoring semantics. Scored only coordinate-bearing observations assigned to each H3 cell. Preserved non-spatial aggregates and missing-geometry records as context only. Added explicit sparse-cell and single-source dampening, and kept RADR/fusion additionally dampened without multiple source families in the cell. Updated Phase 12 scope from knowledge graph planning to approved H3 cell-level scoring and deferred graph, Bayesian, map UI, and reporting work.
Risks / gaps: Cell scores are local public-source feature summaries only. They do not imply surveillance coverage, operational status, feed access, complete observability, or representative city coverage. Missing source families, feature families, and observations remain uncertainty and data gaps, not low exposure evidence. No live fetching, scraping, personal data, map UI, Bayesian modeling, factor graphs, knowledge graph logic, or misuse-enabling operational guidance was added.
Next step: Plan knowledge graph explanations, map/reporting layers, or uncertainty modeling only after explicit scope approval and with the same public-source governance constraints.

## 2026-05-06 Phase 13 Route Exposure Public-Sample Scoring

Date: 2026-05-06
Agent / subagent: Codex
Task: Started and completed Phase 13 by adding file-backed route exposure scoring over H3-indexed public sample observations.
Files changed: `src/uts_signature/route_scoring.py`, `src/uts_signature/schemas.py`, `src/uts_signature/cli.py`, `tests/test_route_scoring.py`, route fixtures under `tests/fixtures/routes/`, `tests/test_repo_contract.py`, README, concept docs, governance docs, status docs, phase registry, public source backlog, model phasing plan, and `CODEX.md`.
Tests run: `python -m pytest tests/test_route_scoring.py` passed with 12 tests; `python -m ruff check .` passed; `python -m pytest` passed with 132 tests; `python -m uts_signature.cli public-sample route-score --sample-path tests/fixtures/public_samples/multi_source_osm_gtfs_city_open_data_fixture --route-file tests/fixtures/routes/test_route_through_observations.json --h3-resolution 9 --buffer-radius-m 75 --pretty` returned route metadata, 2 traversed H3 cells, 10 nearby observations, route-level vectors, segment summaries, data gaps, provenance, and no coverage claim.
Decisions made: Used local route JSON only. Represented route geometry as straight sampled segments between user-supplied coordinates without live routing, geocoding, or map matching. Used a transparent local point-to-segment distance approximation to identify nearby observations. Reused H3 cell-level scoring and aggregated route scores with a max-by-vector rule over traversed or nearby scored H3 cells, preserving peak H3 cells per vector. Preserved non-spatial observations as context only.
Risks / gaps: Route geometry and proximity are approximate. Route scores are public-source feature exposure estimates only and do not imply surveillance coverage, operational status, feed access, complete observability, or route safety. Missing route observations, source families, feature families, and unobserved cells remain uncertainty and data gaps, not low exposure evidence. No live fetching, geocoding, routing, scraping, personal data, map UI, Bayesian modeling, factor graphs, knowledge graph logic, or misuse-enabling operational guidance was added.
Next step: Plan knowledge graph explanations, map/reporting layers, or uncertainty modeling only after explicit scope approval and with the same public-source governance constraints.
