---
name: vanguard-factor-modeling
description: Use when changing VANGUARD factor definitions, factor scoring, or explanations.
---

name: vanguard-factor-modeling
description: Apply VANGUARD as the factor schema across UTS vectors.
when to use: Use when changing factor definitions, factor scoring, or explanations.
workflow: Read VANGUARD docs and configs, then update schemas, scoring, explanations, tests, and docs consistently.
files to inspect: src/uts_signature/vanguard.py, src/uts_signature/schemas.py, configs/vanguard_factors.yaml, docs/concept/vanguard_factor_model.md
outputs: Factor definitions, vector-by-factor scoring support, explanation updates, tests.
validation checklist: All eight factors are defined; factors remain dimensions and not output vectors; factor scores are bounded.
public-repo checks: Do not add sensitive examples or misuse-oriented factor guidance.
