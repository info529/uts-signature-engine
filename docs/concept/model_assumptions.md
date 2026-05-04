# Model Assumptions

- The model uses public or approved data for real examples.
- Synthetic data is test-only and must stay under `data/samples/test_fixtures/`.
- Synthetic data must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.
- Synthetic fixtures are not representative of any real city or real surveillance environment.
- Fixture outputs must be marked `data_status: test_fixture_only` and `not_for_model_validation: true`.
- Real examples must come from public-source data with provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations.
- Private CCTV coverage is usually incomplete or invisible to public data.
- Telecom infrastructure and telemetry have major public-data blind spots.
- Platform telemetry is not directly observable in this MVP.
- Proprietary data broker holdings are outside scope.
- Classified or controlled systems are outside scope.
- Confidence scores must reflect data gaps and source limitations.

Non-goals include live API fetching until explicitly approved, personal data ingestion in the MVP, evasion guidance, exploit guidance, collection tasking, and operational targeting.
