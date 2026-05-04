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

## Phase 01 City Baseline Scoring

Phase 01 implements a city-level baseline signature from synthetic/public-safe profiles in `data/samples/synthetic_city_features.json`. The fixture contains generic profiles such as `baseline_metro`, `transit_hub_city`, and `commercial_border_city`. These profiles are hand-authored synthetic examples for deterministic testing and do not represent real surveillance coverage.

Each primary UTS vector is scored from VANGUARD factor indicators:

- feature values are normalized from 0.0 to 1.0
- factor scores are converted to 0 to 100
- vector scores are weighted averages of the eight factor scores using `configs/scoring_weights.yaml`
- missing vector-factor indicators are represented as data gaps, not hidden inferred evidence

`radr_fusion` is computed with a transparent cross-vector overlap rule. For each VANGUARD factor, the model averages the corresponding factor scores across the five primary vectors. If a synthetic RADR/fusion indicator is present for that factor, the final RADR factor score combines 65% cross-vector overlap with 35% explicit synthetic RADR signal. If no explicit RADR indicator is present, the overlap score is used directly.

Confidence reflects feature coverage, synthetic/public-safe source status, scoring transparency, and data gaps. Synthetic fixtures are capped below `high` confidence unless a future phase explicitly documents a stronger basis.
