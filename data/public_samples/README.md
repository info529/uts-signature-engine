# Public Samples

This directory is reserved for governed public-source sample data and local public-sample format fixtures.

Every sample directory must include `source_manifest.yaml` with provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations. Samples must be non-sensitive, public-safe, and must not include personal data.

Phase 03 supports local file-backed OSM/Overture-style GeoJSON samples only. It does not implement live fetching, Overpass calls, OSMnx downloads, Overture downloads, protected scraping, point-radius scoring, H3, or dynamic map UI.

Synthetic data belongs only under `data/samples/test_fixtures/` and must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons.
