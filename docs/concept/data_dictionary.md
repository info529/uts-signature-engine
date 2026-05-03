# Data Dictionary

- LocationInput: User-provided location string or coordinate input.
- AnalysisArea: Spatial area derived from city, coordinate, radius, or future route inputs.
- ObservedFeature: Public, approved, or synthetic indicator used by scoring.
- UTSVector: One of the six exposure output domains.
- VanguardFactor: One of the eight VANGUARD scoring and explanation dimensions.
- VectorFactorScore: Score for one UTS vector and one VANGUARD factor.
- ExposureFactor: Feature contribution to a vector or factor score.
- SignatureScore: Full six-vector score with factor breakdowns and confidence.
- EvidenceSource: Documented source for an observed feature.
- ScenarioProfile: Optional public-safe activity profile for future scenario modeling.
- ForecastRun: Future time-window or scenario run record.
- ModelRun: Metadata for a scoring run.
- ConfidenceRating: Bounded confidence label.
- ExplanationDriver: Human-readable driver that cites vector and factor context.
