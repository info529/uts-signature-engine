---
name: codex-ledger-discipline
description: Use for maintaining append-only Codex project memory and phase status updates.
---

name: codex-ledger-discipline
description: Maintain append-only Codex project memory.
when to use: Use for every meaningful task and every phase change.
workflow: Read CODEX.md template, append a new entry, and update phase registry/current context when phase changes.
files to inspect: CODEX.md, docs/status/current_context.md, docs/status/phase_registry.yaml, docs/status/backlog.md
outputs: Ledger entry and status updates.
validation checklist: CODEX.md appended; prior entries preserved; phase-changing tasks update status files.
public-repo checks: Ledger entries must be public-safe and avoid sensitive details.
