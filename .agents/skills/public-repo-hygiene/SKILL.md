---
name: public-repo-hygiene
description: Use when checking repository content, examples, fixtures, docs, and data for public safety.
---

name: public-repo-hygiene
description: Keep all repository content safe for public release.
when to use: Use when adding examples, fixtures, docs, hooks, outputs, or data source references.
workflow: Inspect changed files for secrets, private data, classified markings, non-public datasets, and sensitive operational details.
files to inspect: docs/governance/public_repo_policy.md, src/uts_signature/public_repo.py, .gitignore, data/samples/*
outputs: Hygiene findings, scanner updates, tests, docs.
validation checklist: No secrets; no personal data; examples are synthetic or approved public data; provenance documented.
public-repo checks: Treat all files as public.
