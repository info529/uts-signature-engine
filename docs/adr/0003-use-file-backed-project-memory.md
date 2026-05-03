# ADR 0003: Use File-Backed Project Memory

## Status

Accepted

## Decision

All durable context must be written to repository files.

## Context

Codex tasks need persistent context across sessions. Public-repo visibility also requires explicit, reviewable decisions.

## Consequences

`CODEX.md`, `docs/status/current_context.md`, `docs/status/phase_registry.yaml`, and ADRs are source-of-truth memory. Meaningful tasks append `CODEX.md`.
