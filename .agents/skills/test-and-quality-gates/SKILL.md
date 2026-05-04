---
name: test-and-quality-gates
description: Use before completing code, documentation, workflow, or repository contract changes.
---

name: test-and-quality-gates
description: Run and maintain lint, tests, and repository contract checks.
when to use: Use before completing any code or workflow change.
workflow: Run focused tests, then broader tests when practical. Run ruff when dependencies are available. Document failures.
files to inspect: tests/*, pyproject.toml, .github/workflows/ci.yml, pre-commit-config.yaml
outputs: Tests, quality config, verification summary.
validation checklist: Tests cover changed behavior; CI runs lint and tests; failures are documented.
public-repo checks: Test fixtures are synthetic and public-safe.
