# Current Context

Active phase: `phase_04_real_public_source_import_workflow`

Current branch: `phase/04-real-public-source-import-workflow`

Phase 01 is complete as a scoring-engine and fixture-validation phase, not a real-data validation phase. Test fixtures are quarantined under `data/samples/test_fixtures/` and must not be treated as representative city data, model calibration data, demos, evidence claims, screenshots, validation, or city comparisons.

Next recommended phase after Phase 04: add a real public-source sample through the offline import workflow or implement a city open data adapter with the same manifest, attribution, and checksum controls.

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
