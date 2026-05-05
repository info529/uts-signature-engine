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

## Phase 03

- Complete local file-backed OSM/Overture GeoJSON ingestion with mandatory manifest validation.
- Keep missing feature families as data gaps.
- Keep live fetching and point-radius scoring deferred.

## Phase 04

- Implement real public-source import workflow for externally downloaded OSM/Overture-style files.
- Require source manifest fields for attribution, license, retrieval, redistribution, checksums, public-repo safety, and limitations.
- Keep live fetching disabled.
- Do not add real city data until provenance and license review are complete.
- Next expansion should add a first real public sample through this workflow or a city open data adapter using the same governance controls.

## Later Phases

- Add point-radius analysis areas after real public-source import governance is tested.
- Add H3 spatial aggregation.
- Add knowledge graph explanations.
- Add Bayesian or factor graph uncertainty after weighted scoring is validated.
- Add UI dashboard only after backend outputs stabilize.
