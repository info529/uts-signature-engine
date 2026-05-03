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
