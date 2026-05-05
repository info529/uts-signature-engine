# Data Source Policy

Approved initial sources:

- public OSM data
- Overture data
- city open data
- sample files with documented provenance

Synthetic data is allowed only as isolated test fixtures under `data/samples/test_fixtures/`. It must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.

Future real public samples must include provenance, license, retrieval method, retrieval date, source URL, transformation notes, limitations, and public-repo safety review.

Local public samples must include `source_manifest.yaml`. Validation rejects missing manifests, high personal-data risk, non-public-safe manifests, unknown license status for public-safe data, synthetic test fixture source types, undeclared raw files, and checksum mismatches.

Real public OSM/Overture-style exports must be obtained outside this repository. Before any raw file is committed or scored, the manifest must document source URL, license or terms, license status, attribution requirements, retrieval method, retrieval date, retrieval tool, retrieval query or area, downloader, transformation notes, limitations, redistribution notes, derived-output license notes, public-repo safety status, personal-data risk, raw-file declarations, and checksums where available.

If `include_in_public_repo` is true, `license_or_terms_status` must be `known`. If `attribution_required` is true, `attribution_text` must be present. No manifest may claim real surveillance coverage.

Disallowed sources:

- protected systems
- stolen or leaked data
- classified or controlled data
- proprietary or non-public datasets without explicit approval
- personal data ingestion in the MVP

Future source onboarding requires documentation of provenance, license, freshness, limitations, and public-repo safety review.
