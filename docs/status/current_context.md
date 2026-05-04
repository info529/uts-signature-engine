# Current Context

Active phase: `phase_01_city_baseline_signature`

Current branch: `phase/01-city-baseline-signature`

The repository is implementing the Phase 01 city baseline UTS signature MVP for defensive analytic exposure modeling. Phase 01 is limited to a transparent weighted city-level baseline using synthetic/public-safe city profiles, explicit scoring weights, vector-by-factor outputs, confidence labels, explanation drivers, and data gaps.

Do not add live API calls, live geocoding, live data fetching, web app UI, map UI, probabilistic modeling, Bayesian modeling, factor graph modeling, knowledge graph logic, personal data ingestion, or sensitive operational examples.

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
