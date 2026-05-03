# Codex Project Setup

This directory contains Codex-native project configuration examples, hooks, and subagent role instructions.

Codex hooks require the documented hooks feature flag in the Codex environment that runs them. Project-local `.codex` configuration must be explicitly trusted before hooks are enabled.

The hook scripts are guardrails, not a substitute for review. They are conservative, non-destructive checks intended to warn or block obvious unsafe patterns. The repository remains usable even if hooks are not enabled.

Public-repo hygiene is mandatory even when hooks are disabled. Do not add secrets, personal data, classified markings, protected data, proprietary datasets, operationally sensitive examples, exploit guidance, evasion guidance, or bypass guidance.
