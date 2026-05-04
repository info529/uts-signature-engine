# Data Source Policy

Approved initial sources:

- public OSM data
- Overture data
- city open data
- sample files with documented provenance

Synthetic data is allowed only as isolated test fixtures under `data/samples/test_fixtures/`. It must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.

Future real public samples must include provenance, license, retrieval method, retrieval date, source URL, transformation notes, limitations, and public-repo safety review.

Local public samples must include `source_manifest.yaml`. Validation rejects missing manifests, high personal-data risk, non-public-safe manifests, unknown license status for public-safe data, synthetic test fixture source types, and undeclared raw files.

Disallowed sources:

- protected systems
- stolen or leaked data
- classified or controlled data
- proprietary or non-public datasets without explicit approval
- personal data ingestion in the MVP

Future source onboarding requires documentation of provenance, license, freshness, limitations, and public-repo safety review.
