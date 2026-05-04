---
name: uts-modeling
description: Use when adding or reviewing UTS exposure vector scoring, schemas, or outputs.
---

name: uts-modeling
description: Model UTS exposure vectors and vector-level outputs.
when to use: Use when adding or reviewing UTS vector scoring, schemas, or outputs.
workflow: Read AGENTS.md, CODEX.md, vector docs, model phasing plan, safety policy, and current tests. Keep outputs bounded and explainable.
files to inspect: src/uts_signature/vectors.py, src/uts_signature/scoring.py, docs/concept/uts_signature_model.md, configs/uts_vectors.yaml
outputs: Vector constants, scoring behavior, tests, docs, and CODEX.md entry.
validation checklist: All six vectors are present; scores are 0 to 100; no phase overreach; tests pass or failures are documented.
public-repo checks: Use synthetic or approved public data only; no personal data or operational misuse content.
