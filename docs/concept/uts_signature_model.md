# UTS Signature Model

The UTS signature is a six-vector exposure estimate for a location, radius, time window, and optional activity profile.

The six vectors are:

1. `visual_physical`
2. `electronic_signals`
3. `cyber_financial`
4. `travel`
5. `online_activity_services`
6. `radr_fusion`

Vectors are exposure domains and final score outputs. VANGUARD factors are scoring and explanation dimensions applied across each vector. A vector-by-factor matrix lets the model explain why a vector is high or low without confusing output domains with explanatory factors.

The initial model starts with weighted exposure scoring because it is transparent, testable, and easy to review in a public repository. It should expose assumptions, confidence, drivers, and data gaps before introducing more complex methods.

Later phases may add H3 cells for spatial aggregation, knowledge graphs for driver relationships, Bayesian modeling for uncertainty, and factor graphs for structured dependencies. Those additions must preserve public-data-only assumptions and avoid operational misuse.

## Phase 01 Scoring Engine and Fixture Validation

Phase 01 implements the transparent weighted scoring engine and validates it with test-only fixtures in `data/samples/test_fixtures/city_feature_fixtures.json`. The fixtures are hand-authored synthetic test data. They are not representative of any real city, real surveillance environment, or real public-source evidence base.

Synthetic data is test-only. It must not be used for model calibration, weight tuning, demos, evidence claims, screenshots, validation, or city comparisons. Real examples must come from documented public-source data with provenance.

Each primary UTS vector is scored from VANGUARD factor indicators:

- feature values are normalized from 0.0 to 1.0
- factor scores are converted to 0 to 100
- vector scores are weighted averages of the eight factor scores using `configs/scoring_weights.yaml`
- missing vector-factor indicators are represented as data gaps, not hidden inferred evidence
- fixture outputs are marked `data_status: test_fixture_only` and `not_for_model_validation: true`

`radr_fusion` is computed with a transparent cross-vector overlap rule. For each VANGUARD factor, the model averages the corresponding factor scores across the five primary vectors. If a fixture RADR/fusion indicator is present for that factor, the final RADR factor score combines 65% cross-vector overlap with 35% explicit fixture signal. If no explicit RADR indicator is present, the overlap score is used directly.

Confidence reflects feature coverage, source status, scoring transparency, and data gaps. Test fixtures are capped at `low-medium` and cannot produce high-confidence outputs.

## Phase 06 Coverage-Aware Public-Sample Scoring

Phase 06 separates observed feature intensity from final UTS exposure scoring for file-backed public samples.

`raw_observed_score` preserves the transparent weighted result from observed local features. `coverage_adjusted_score` and `final_score` apply a dampening factor based on feature-family completeness, source-family coverage, geographic scope limitations, and data gaps.

This distinction is required because a tiny OpenStreetMap extract can contain dense local building, road, transit, or commercial tags while still being incomplete as an analytic basis for city-level UTS exposure. High local density is an observed signal, not proof of broad source coverage or real-world system coverage.

Missing public-source families and missing feature families are treated as unknowns and data gaps. They reduce confidence and dampen final scores; they are not scored as evidence of low exposure. A valid manifest and checksum improve data integrity confidence, but they do not override analytic coverage limits.

`radr_fusion` is especially sensitive to source diversity. Single-source geospatial evidence may contribute a raw observed signal through cross-vector overlap, but final RADR/fusion scoring is dampened when cross-source corroboration is sparse.

## Phase 07 GTFS Public Transit Source Family

Phase 07 adds file-backed GTFS static feeds as a second public source family. GTFS contributes aggregate public transit schedule and stop-structure observations to travel, visual/physical context, and RADR/fusion coverage.

GTFS improves source-family coverage when combined with OSM or Overture-style geospatial basemap data, but it still does not imply complete UTS observability. It does not contain rider identity, payment, account, device, or realtime movement records in this project. Missing GTFS files produce validation errors or data gaps.

## Phase 08 Multi-Source Public Sample Composition

Phase 08 composes multiple governed file-backed source families into one public-sample scoring input. The scoring engine still receives transparent bounded feature values; the composition layer adds auditable source-family provenance before scoring.

Composition improves coverage when independent source families are present, but final scores remain coverage-adjusted. RADR/fusion is still dampened unless source-family diversity provides corroborating evidence across the public sample. A multi-source sample is not a claim of complete observability, citywide coverage, or real surveillance coverage.

Duplicate feature names are handled with documented aggregation rules and warnings. Source-specific observations remain available in output provenance so aggregation does not hide conflicts or source limitations.

## Phase 09 City Open Data Source Family

Phase 09 adds municipal open data as a third file-backed source family. City open data can add public metadata proxies for traffic sensors, public camera metadata, public Wi-Fi assets, parking or toll assets, public facilities, and civic infrastructure.

These inputs are bounded coverage signals only. Published public camera metadata does not mean camera/feed access, recognition capability, operational status, telemetry, retention, or surveillance coverage. Personal-data-like fields are rejected and nonessential text fields are stripped before feature observations are scored.

Adding `city_open_data` can improve source-family coverage when combined with OSM/Overture and GTFS, but final scores and RADR/fusion remain coverage-adjusted and uncertainty-aware.

## Phase 10 H3 Geospatial Indexing

Phase 10 adds H3 cell assignment and cell-level feature summaries for governed file-backed public samples. This is a spatial indexing scaffold, not a scoring replacement.

The spatial indexing path assigns coordinate-bearing public-source observations to H3 cells at a configured resolution. Point observations use provided latitude/longitude directly. Polygon and line observations use centroid approximation for now. Observations without usable geometry are retained as non-spatial observations and data gaps rather than inferred or scored as zero.

Cell summaries report feature names, feature counts, source families present, provenance references, data gaps, and limitations. They do not claim surveillance coverage, operational status, capability, feed access, or complete observability.

## Phase 11 Point-Radius Public-Sample Scoring

Phase 11 adds point-radius scoring against already-imported, manifest-governed public samples. A query supplies latitude, longitude, radius in meters, and an H3 resolution. The model indexes the local sample, filters coordinate-bearing observations using a transparent haversine distance calculation, aggregates selected observations into a local feature set, and reuses the existing coverage-aware UTS/VANGUARD scoring path.

Non-spatial source-level aggregates and missing-geometry observations are preserved as context only. They do not inflate local point-radius scores. Missing nearby observations, missing source families, and missing feature families remain data gaps and confidence limits, not evidence of low exposure.

Point-radius outputs include raw observed scores, coverage-adjusted final scores, VANGUARD factor breakdowns, confidence, local observation counts, source-family coverage, feature-family coverage, spatial coverage summary, provenance, limitations, and an explicit no-coverage-claim marker. The result estimates local public-source feature exposure only. It does not perform live lookup or geocoding and does not claim surveillance coverage, operational status, complete observability, or cell-level UTS scoring.

## Phase 12 H3 Cell-Level Public-Sample Scoring

Phase 12 adds UTS/VANGUARD scoring for H3 cells from already-indexed, manifest-governed public samples. Each cell score is computed only from coordinate-bearing observations assigned to that H3 cell. Non-spatial source-level aggregates and missing-geometry observations are retained as context and data gaps, but they do not increase local cell scores.

Cell scoring preserves `raw_observed_score` for observed local feature intensity and reports `coverage_adjusted_score` / `final_score` after dampening for sparse observations, single-source evidence, missing source families, missing feature families, and other data gaps. RADR/fusion receives additional dampening when a cell lacks multiple source families.

H3 cell-level scoring is local public-source feature scoring only. It is not a map UI, not evidence of actual surveillance coverage, not operational status, and not complete observability. Missing data means uncertainty, not low exposure. Future map rendering, knowledge graph explanations, Bayesian modeling, and factor graph logic remain deferred.

## Phase 13 Route Exposure Scoring

Phase 13 adds route scoring against already-imported, manifest-governed public samples. A route supplies an ordered coordinate sequence and an optional route id/name. The model samples straight segments between supplied points, converts sampled points to H3 cells, identifies coordinate-bearing public-source observations within a configured route buffer, and reuses H3 cell-level scoring for local route exposure.

Route aggregation is explicit: for each UTS vector, the route final score is the maximum coverage-adjusted final score among traversed or nearby scored H3 cells. The route output preserves the peak H3 cell per vector and top contributing cells and drivers. This max rule is intentionally conservative for route summaries because it preserves local peak exposure instead of averaging it away.

Route scoring preserves raw observed scores and coverage-adjusted final scores. Sparse and single-source route segments lower confidence and are reported as data gaps. RADR/fusion remains strongly dampened unless multiple source families are observed along the route. Non-spatial observations remain context only and do not inflate route scores.

Route scoring is approximate. It does not use a routing engine, live routing, geocoding, map matching, dynamic map UI, Bayesian modeling, factor graphs, or knowledge graph logic. Route scores estimate public-source feature exposure only and are not surveillance coverage or operational status. Missing data means uncertainty, not low exposure.
