# Current Context

Active phase: `phase_00_repo_operating_system`

The repository is being established as a public, Codex-only project for defensive analytic UTS exposure signature modeling. Phase 00 is limited to scaffolding, governance, public-repo hygiene, Codex workflow files, placeholder code, synthetic fixtures, and tests.

Do not build the full model yet. Do not add live API calls, live geocoding, live data fetching, web app UI, map UI, probabilistic modeling, factor graph modeling, personal data ingestion, or sensitive operational examples.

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

Phase 01 has not been implemented. No live data fetching, secrets, Claude-specific files, or Claude-specific references were added.
