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
