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
