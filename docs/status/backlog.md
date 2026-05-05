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

- Complete. Real public-source import workflow exists for externally downloaded OSM/Overture-style files.
- Source manifests require attribution, license, retrieval, redistribution, checksums, public-repo safety, and limitations.
- Live fetching remains disabled.

## Phase 05

- Complete. Added `data/public_samples/osm_portland_me_monument_square/` as the first license-reviewed real public geospatial sample.
- Preserve OpenStreetMap attribution and ODbL notes in sample manifests and derived outputs.
- Keep the sample explicitly small, incomplete, low-confidence, and unsuitable for city comparison or model calibration.
- Keep missing feature families as data gaps, not zero exposure.
- Next expansion should plan point-radius scope only after explicit approval.

## Later Phases

- Add point-radius analysis areas after real public-source import governance is tested and point-radius scope is approved.
- Add H3 spatial aggregation.
- Add knowledge graph explanations.
- Add Bayesian or factor graph uncertainty after weighted scoring is validated.
- Add UI dashboard only after backend outputs stabilize.
