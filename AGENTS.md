# Codex Project Instructions

This is a Codex-only repository for Codex CLI and Codex app workflows. Claude-specific files, Claude agent configs, Claude commands, and Claude references are out of scope.

This is a public repository. Treat every file, example, fixture, generated output, code comment, commit, issue, and pull request as publicly visible and public-safe.

## Required Reading

Before any meaningful task, Codex must read:

1. `CODEX.md`
2. `docs/status/current_context.md`
3. `docs/status/phase_registry.yaml`
4. `docs/status/backlog.md`
5. `docs/concept/model_phasing_plan.md`
6. `docs/concept/vanguard_factor_model.md`
7. `docs/governance/safety_policy.md`
8. `docs/governance/public_repo_policy.md`

## Durable Memory

`CODEX.md` is append-only project memory. Every meaningful task must append an entry using the template in that file.

Phase-changing tasks must update both:

- `docs/status/phase_registry.yaml`
- `docs/status/current_context.md`

## Definition of Done

A meaningful task is done only when:

- code is implemented
- tests are added or updated
- tests pass, or failures are documented
- docs are updated when behavior, scope, or workflow changes
- `CODEX.md` is appended

## Safety Scope

Allowed work includes defensive exposure assessment, OPSEC awareness, analytic sensemaking, public-data research, educational modeling, and uncertainty-aware visualization.

Do not provide exploit guidance, surveillance evasion guidance, collection tasking, surveillance bypass guidance, credential theft support, stalking support, targeting of individuals, ingestion of personal data in the MVP, or use of stolen, leaked, classified, proprietary, protected, or scraped protected data.

Outputs should explain exposure, confidence, drivers, and data gaps. Outputs must not provide instructions for avoiding, defeating, bypassing, or exploiting surveillance systems.
