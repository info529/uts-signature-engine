# Model Phasing Plan

## Phase 1: Weighted City Baseline

Implement a transparent city-level baseline using synthetic and approved public indicators. The output is a six-vector UTS signature with VANGUARD factor breakdowns, confidence, drivers, and data gaps.

## Phase 2: Public-Source City Feature Ingestion

Add governed public-source city feature ingestion before real city examples or point-radius expansion. Every sample must document provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations.

## Phase 3: File-Backed Public Sample Adapter

Read local OSM/Overture-style files with mandatory manifest validation. Missing public-source feature families remain data gaps, not zero exposure.

## Phase 4: Real Public Source Import Workflow

Support externally downloaded public geospatial files with source manifests, attribution fields, license fields, retrieval provenance, checksum validation, and import reports. Do not implement live fetching.

## Phase 5: First Real Public Geospatial Sample

Add one small, license-reviewed real public geospatial sample through the offline import workflow. The sample must include manifest provenance, attribution, license or terms status, retrieval metadata, raw file checksums, limitations, redistribution notes, feature extraction, scoring, and provenance-preserving output.

## Phase 6: Coverage-Aware Scoring

Separate raw observed feature intensity from coverage-adjusted final public-sample scores. Damp final scores and confidence when source-family coverage, feature-family completeness, geographic scope, or data gaps are limited.

## Phase 7: GTFS Source Family Adapter

Add file-backed GTFS static feed support as a second public source family. Read only local manifest-governed GTFS directories or zip files; extract aggregate public transit schedule and stop-structure features without live fetching.

## Phase 8: Multi-Source Public Sample Composition

Compose multiple governed file-backed source families, starting with OSM/Overture and GTFS, into one auditable public-sample scoring input. Preserve per-source manifests, import reports, raw-file checks, feature observations, aggregation warnings, source-family coverage, feature-family coverage, and data gaps. Do not add live fetching, H3, point-radius scoring, probabilistic modeling, factor graphs, knowledge graphs, or map UI.

## Phase 9: City Open Data Source Family Adapter

Add a file-backed municipal open data adapter for local GeoJSON, CSV, and JSON files. Support reviewed public metadata dataset types such as traffic sensors, public camera metadata, public Wi-Fi assets, parking or toll assets, public facilities, and civic infrastructure. Reject personal-data-like fields, strip nonessential text fields, preserve provenance, and avoid claims of active surveillance, access, telemetry, retention, or capability.

## Phase 10: H3 Geospatial Indexing

Add H3 grid assignment and cell-level feature summaries for governed file-backed public sample observations. Preserve non-spatial observations when geometry is missing. Use centroid approximation for polygon handling. Do not add map UI or cell-level UTS scoring.

## Phase 11: Point-Radius Model

Add coordinate and radius inputs to estimate local public-source feature exposure around an analysis area using already-imported, manifest-governed public samples. Keep live geocoding, live API calls, map UI, and cell-level UTS scoring out until data source policies and scope are approved.

## Phase 12: H3 Cell-Level Scoring

Score H3 cells from already-imported, manifest-governed public samples. Preserve raw observed scores and coverage-adjusted final scores, dampen sparse and single-source cells, report missing source and feature families as data gaps, and keep non-spatial observations as context only. Do not add map UI, live fetching, Bayesian modeling, factor graphs, knowledge graph logic, or surveillance coverage claims.

## Phase 13: Route Exposure Scoring

Score ordered coordinate routes against already-imported, manifest-governed public samples. Convert sampled route segments to H3 cells, find nearby coordinate-bearing observations with transparent distance calculations, aggregate H3 cell scores with a max-by-vector rule, preserve peak cells and segment summaries, and report confidence, data gaps, limitations, provenance, and no coverage claim. Do not add live routing, geocoding, map matching, map UI, Bayesian modeling, factor graphs, or knowledge graph logic.

## Phase 14: Knowledge Graph Explanations

Represent relationships among features, vectors, factors, evidence sources, and explanations in a graph structure.

## Phase 15: Bayesian / Factor Graph Uncertainty

Introduce probabilistic uncertainty only after weighted scoring is stable and documented.

## Phase 16: UI Dashboard

Build a dashboard for signature cards, radar charts, vector-by-factor matrices, top drivers, confidence, and data gaps.
