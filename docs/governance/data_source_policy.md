# Data Source Policy

Approved initial sources:

- public OSM data
- Overture data
- city open data
- sample files with documented provenance

Synthetic data is allowed only as isolated test fixtures under `data/samples/test_fixtures/`. It must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.

Future real public samples must include provenance, license, retrieval method, retrieval date, source URL, transformation notes, limitations, and public-repo safety review.

Local public samples must include `source_manifest.yaml`. Validation rejects missing manifests, high personal-data risk, non-public-safe manifests, unknown license status for public-safe data, synthetic test fixture source types, undeclared raw files, and checksum mismatches.

Multi-source public samples must include a top-level `sample_manifest.yaml` and one governed `source_manifest.yaml` per source family under `sources/<source_family>/`. Each source manifest owns its own raw-file declarations, checksums, provenance, license or terms status, public-repo safety status, and limitations. The combined sample manifest does not replace source-family manifests.

Real public OSM/Overture-style exports must be obtained outside this repository. Before any raw file is committed or scored, the manifest must document source URL, license or terms, license status, attribution requirements, retrieval method, retrieval date, retrieval tool, retrieval query or area, downloader, transformation notes, limitations, redistribution notes, derived-output license notes, public-repo safety status, personal-data risk, raw-file declarations, and checksums where available.

Real public GTFS static feeds must also be obtained outside this repository and reviewed per feed or agency. A committed GTFS feed requires known license or terms status, attribution when required, public-repo safety status `yes`, low personal-data risk, raw-file declarations, checksum coverage, redistribution notes, and documentation that the feed contains schedule and stop structure only. Realtime feeds, rider records, payment records, account records, device records, and personal data are out of scope.

Multi-source composition may combine reviewed OSM/Overture, GTFS, and city open data families only from local declared files. It must not fetch live data, scrape protected systems, infer missing source families as low exposure, or claim real surveillance coverage. GTFS raw data remains blocked from public samples until feed-specific redistribution review is complete.

Point-radius scoring may run only against already-imported, manifest-governed public samples. It must not geocode, fetch, scrape, infer missing observations as low exposure, use non-spatial aggregates as local spatial evidence, or claim surveillance coverage.

H3 cell-level scoring may run only against already-imported, manifest-governed public samples. It must use only coordinate-bearing observations assigned to the selected H3 cell as local scoring evidence. It must preserve non-spatial observations as context only, dampen sparse and single-source cells, report missing source and feature families as data gaps, and avoid surveillance coverage claims.

Route scoring may run only against already-imported, manifest-governed public samples and user-provided local route JSON. It must not geocode, fetch, route, map-match, scrape, infer missing observations as low exposure, use non-spatial aggregates as local route evidence, or claim surveillance coverage.

Real city open data files must be obtained outside this repository and reviewed per dataset. A committed municipal dataset requires known license or terms status, attribution when required, public-repo safety status `yes`, low or reviewed medium personal-data risk, raw-file declarations, checksum coverage, redistribution notes, and documentation that records describe public asset metadata only. Public camera metadata must not include feed URLs, credentials, access instructions, private cameras, recognition capability claims, operational status claims, retention claims, or surveillance-tasking logic. Personal-data-like fields must be rejected or stripped before feature observation.

If `include_in_public_repo` is true, `license_or_terms_status` must be `known`. If `attribution_required` is true, `attribution_text` must be present. No manifest may claim real surveillance coverage.

Disallowed sources:

- protected systems
- stolen or leaked data
- classified or controlled data
- proprietary or non-public datasets without explicit approval
- personal data ingestion in the MVP

Future source onboarding requires documentation of provenance, license, freshness, limitations, and public-repo safety review.
