---
name: safety-and-scope-review
description: Use when reviewing changes for defensive analytic scope, safety policy, and misuse risk.
---

name: safety-and-scope-review
description: Review project changes for defensive analytic scope and misuse risk.
when to use: Use for safety-sensitive docs, scanners, model outputs, examples, and source onboarding.
workflow: Read safety policy, public repo policy, data source policy, changed files, and tests. Flag disallowed content.
files to inspect: docs/governance/safety_policy.md, docs/governance/public_repo_policy.md, src/uts_signature/safety.py, tests/test_safety_scope.py
outputs: Safety findings, scanner updates, docs, tests.
validation checklist: Disallowed terms are flagged; outputs explain exposure and uncertainty, not evasion or bypass steps.
public-repo checks: No secrets, personal data, protected data, or operational examples.
