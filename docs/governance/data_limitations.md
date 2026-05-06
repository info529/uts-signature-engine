# Data Limitations

Public data is incomplete. Source freshness, local coverage, and collection methods can vary widely.

Mapped camera data is sparse and inconsistent. Private, commercial, and government systems may not be observable. Telecom and platform telemetry are not available to the MVP and must be represented as blind spots, not inferred as facts.

Confidence ratings must reflect these gaps and avoid implying precision that the data cannot support.

Synthetic data is test-only. It must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons. Synthetic fixtures are not representative of any real city, real surveillance environment, or public-source evidence base.

Real examples must come from public-source data with documented provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations. Until public-source ingestion is implemented, fixture-mode outputs must remain marked `data_status: test_fixture_only` and `not_for_model_validation: true`.

Phase 03 local public samples prove file-backed ingestion only. A tiny illustrative sample is not representative of a real city and must not be treated as high-confidence evidence. Missing OSM/Overture feature families must be reported as data gaps rather than scored as zero exposure.

Phase 04 import reports prove provenance and file-governance readiness only. A valid manifest, checksum, and attribution record do not make a sample complete, representative, or high-confidence. Externally downloaded public files can still be stale, incomplete, unevenly mapped, incorrectly tagged, or unsuitable for public redistribution. Those limitations must remain visible in scoring outputs and documentation.

Phase 05 includes one tiny OpenStreetMap-derived public sample to prove the real-data file-backed path. It is intentionally small and does not represent Portland, Maine, any broader city area, complete infrastructure, or actual observation coverage. Its output confidence remains low, and unavailable feature families remain data gaps.

Phase 06 requires coverage-adjusted scoring for public samples. Raw observed feature intensity can be high in a tiny local extract, but final UTS vector scores must be dampened when source-family coverage, feature-family completeness, geographic scope, or data gaps are limited. Valid manifest and checksum status improves data integrity confidence only; it does not prove analytic completeness or real-world system coverage. Missing data remains unknown and must not be converted into low exposure evidence.

Phase 07 GTFS support reads local static schedule feeds only. GTFS describes planned public transit stops, routes, trips, and service calendars. It does not describe ridership, payment activity, devices, accounts, individual movement, realtime vehicle positions, or surveillance coverage. Feed licenses vary by agency, so raw GTFS data must not be committed until license and redistribution terms are reviewed.

Phase 08 multi-source composition improves auditability and coverage accounting by combining multiple governed file-backed source families. It does not make a sample complete, citywide, high-confidence, or representative. OSM/Overture and GTFS can corroborate some public geospatial and transit structure, but missing source families and feature families remain uncertainty. Duplicate features are aggregated with documented rules and warnings; source-specific observations remain visible. RADR/fusion remains coverage-dampened unless source-family diversity is sufficient.

Phase 09 city open data support reads local municipal GeoJSON, CSV, or JSON files only. Municipal datasets vary widely in quality, freshness, license, field safety, and coverage. Public camera metadata means published asset metadata only and does not imply feed access, recognition capability, operational status, retention, telemetry, or surveillance coverage. Traffic, public Wi-Fi, parking, facility, and civic infrastructure datasets are coverage proxies with limitations, not complete observability.

Phase 10 H3 indexing is spatial aggregation for governed file-backed public samples. It assigns coordinate-bearing observations to H3 cells and preserves missing-geometry observations outside the grid. Polygon and line geometry are assigned by centroid approximation, which is useful for coarse grouping but not precise location analysis. H3 cell summaries reflect only public-source feature observations present in local files; they are not surveillance coverage, complete observability, operational status, or cell-level UTS scores. Missing geometry and missing source families remain data gaps.

Phase 11 point-radius scoring works only against already-imported, manifest-governed public samples. It does not geocode, fetch, scrape, or look up live data. Nearby observations are selected by transparent distance filtering from coordinate-bearing local records. Non-spatial aggregate observations are preserved as context but do not increase local point-radius scores. Missing nearby observations, missing source families, and missing feature families are uncertainty and coverage limits, not evidence of low exposure. Point-radius output estimates local public-source feature exposure only and must not be read as surveillance coverage, operational status, complete observability, or targeting support.

Phase 12 H3 cell-level scoring works only against already-imported, manifest-governed public samples. It groups coordinate-bearing observations by H3 cell and scores each cell from local public-source feature summaries. Non-spatial aggregates and missing-geometry records remain context only and do not inflate cell scores. Sparse cells, single-source cells, missing source families, and missing feature families are coverage limits and data gaps, so final scores and confidence are dampened. RADR/fusion remains strongly dampened without multiple source families in the cell. Cell scores are not map UI, not evidence of actual surveillance coverage, not operational status, and not complete observability. Missing data means uncertainty, not low exposure.
