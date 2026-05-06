# VANGUARD Factor Model

VANGUARD is the factor schema used to score and explain each UTS vector. It is not the output layer. The output layer is the six-vector UTS signature.

## Factors

1. Visibility: What can be observed physically, digitally, or behaviorally.
2. Activity Pattern: What actions create records, routines, anomalies, or repeatable signatures.
3. Networks / Infrastructure: What systems, platforms, facilities, or infrastructure carry or observe the signal.
4. Geospatial Context: Where exposure is generated through density, proximity, routes, chokepoints, venues, borders, transit nodes, and local context.
5. User / Identity Data: What identifiers, metadata, biometrics, accounts, or attributes can link activity to a person or entity.
6. Architecture / Fusion Maturity: How mature the local technical, commercial, government, or platform ecosystem is for correlation and fusion.
7. Retention / Resolution: How persistent the trace is and how easily fragmented traces can be resolved into a coherent identity or pattern.
8. Devices / Artifacts: What endpoints, sensors, cards, documents, vehicles, accounts, or digital and physical artifacts generate exposure.

Each factor applies across each UTS vector. For example, `geospatial_context` can influence `visual_physical`, `travel`, and `electronic_signals` in different ways. Factor scores support scoring, confidence, and explanation by separating the exposure domain from the evidence dimension.

## Phase 01 Vector-by-Factor Use

Phase 01 applies all eight VANGUARD factors to every UTS vector. The result is a vector-by-factor matrix:

- rows are UTS vectors
- columns are VANGUARD factors
- cells are bounded 0 to 100 factor scores
- vector totals are weighted averages of the factor cells

This keeps the model distinction explicit: UTS vectors are the output domains, while VANGUARD factors explain why each output domain scores higher or lower. The same factor can carry different weights by vector. For example, `geospatial_context` is weighted more strongly for `travel`, while `user_identity_data` is weighted more strongly for `cyber_financial` and `online_activity_services`.

The `radr_fusion` vector is not a black-box fusion model in Phase 01. It uses a documented overlap rule across the other five vectors and optional fixture RADR/fusion indicators. Knowledge graph, Bayesian, and factor graph logic remain deferred to later phases.

The fixture matrix is for unit testing only. Synthetic data must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons. Public-source feature ingestion must provide real provenance before any example is presented as evidence.

## Coverage-Aware Use

For public geospatial samples, VANGUARD factor scores first describe observed local feature intensity. Coverage-aware scoring then dampens final UTS vector scores when the sample has limited feature-family completeness, sparse source-family diversity, narrow geographic scope, or many data gaps.

This means a VANGUARD factor cell can show a high raw observed contribution while the final vector score remains lower. The raw factor evidence remains visible for transparency, but final scores must reflect uncertainty and coverage limits. Missing factor evidence is treated as unknown, not as proof that exposure is low.

RADR/fusion must not be interpreted as strong correlation from a single public geospatial source. It requires cross-source coverage before confidence or final score can rise.

## GTFS Factor Mapping

GTFS static feeds support a narrow public-transit evidence family. Stop counts and feed completeness inform geospatial context; route counts and transfer proxies inform networks/infrastructure; trip counts inform activity pattern; calendar or calendar-dates presence informs retention/resolution of schedule structure.

These factors explain public transit structure only. They do not claim rider tracking, account linkage, realtime observability, or surveillance coverage.

## Multi-Source Corroboration

Phase 08 uses source-family diversity as coverage context for VANGUARD factor scoring. OSM/Overture and GTFS can support overlapping travel and geospatial-context factors, but corroboration remains bounded by manifest validity, feature-family coverage, source-family coverage, and documented limitations.

RADR/fusion requires source-family diversity before final scores or confidence can rise. A single source family can still contribute raw observed factor evidence, but it is not enough to imply mature fusion, complete observability, or real coverage.

## City Open Data Factor Mapping

Municipal open data can support visibility, networks/infrastructure, geospatial context, activity pattern, retention/resolution, and architecture/fusion maturity factors when datasets are reviewed and file-backed. These factors describe published public asset metadata and dataset coverage only.

Public camera metadata contributes to visibility as a documented asset proxy, not as camera access or capability. Traffic sensors, public Wi-Fi, parking/toll assets, facilities, and civic infrastructure records contribute infrastructure and geospatial context with explicit limitations. They do not prove active telemetry, retention, recognition, or surveillance coverage.
