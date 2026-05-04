# Public Samples

This directory is reserved for governed public-source sample data and local public-sample format fixtures.

Every sample directory must include `source_manifest.yaml` with provenance, license, attribution, retrieval method, retrieval date, retrieval tool, source URL, transformation notes, limitations, redistribution notes, raw-file declarations, and checksums when available. Samples must be non-sensitive, public-safe, and must not include personal data.

Phase 03 supports local file-backed OSM/Overture-style GeoJSON samples only. It does not implement live fetching, Overpass calls, OSMnx downloads, Overture downloads, protected scraping, point-radius scoring, H3, or dynamic map UI.

Phase 04 adds the offline import workflow for externally downloaded public OSM/Overture-style files. Use `data/public_samples/_TEMPLATE_public_geospatial_sample/` or `uts-signature sources init-sample --sample-id <id>` to prepare a governed sample directory. Run `uts-signature sources import-report` and `uts-signature sources checksum` before feature extraction or scoring.

Synthetic data belongs only under `data/samples/test_fixtures/` and must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.
