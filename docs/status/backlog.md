# Backlog

## Phase 01

- Closed as scoring-engine and fixture-validation only.
- Keep synthetic data quarantined under `data/samples/test_fixtures/`.
- Do not use synthetic data for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.

## Phase 02

- Use `configs/public_source_catalog.yaml` to select the first governed public-source adapter.
- Start with offline OpenStreetMap or Overture feature extraction from manifest-controlled local samples.
- Implement public-source city feature ingestion before point-radius expansion.
- Define source manifests with provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations.
- Add public-source sample handling under `data/public_samples/` after public-repo safety review.
- Keep personal data, protected sources, live city lookup, live APIs, and dynamic map UI deferred until explicitly approved.

## Later Phases

- Add point-radius analysis areas after public-source city feature extraction is governed and tested.
- Add H3 spatial aggregation.
- Add knowledge graph explanations.
- Add Bayesian or factor graph uncertainty after weighted scoring is validated.
- Add UI dashboard only after backend outputs stabilize.
