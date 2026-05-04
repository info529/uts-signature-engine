# Model Phasing Plan

## Phase 1: Weighted City Baseline

Implement a transparent city-level baseline using synthetic and approved public indicators. The output is a six-vector UTS signature with VANGUARD factor breakdowns, confidence, drivers, and data gaps.

## Phase 2: Public-Source City Feature Ingestion

Add governed public-source city feature ingestion before real city examples or point-radius expansion. Every sample must document provenance, license, retrieval method, retrieval date, source URL, transformation notes, and limitations.

## Phase 3: Point-Radius Model

Add coordinate and radius inputs to estimate local exposure around an analysis area. Keep live geocoding and live API calls out until data source policies are approved.

## Phase 4: H3 Map Layer

Add H3-ready spatial aggregation for public-safe map outputs and test-only fixtures or governed public-source samples.

## Phase 5: Knowledge Graph Explanations

Represent relationships among features, vectors, factors, evidence sources, and explanations in a graph structure.

## Phase 6: Bayesian / Factor Graph Uncertainty

Introduce probabilistic uncertainty only after weighted scoring is stable and documented.

## Phase 7: UI Dashboard

Build a dashboard for signature cards, radar charts, vector-by-factor matrices, top drivers, confidence, and data gaps.
