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
