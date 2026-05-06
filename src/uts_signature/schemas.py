"""Core public-safe schemas for UTS city baseline scoring."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS


class VanguardFactor(BaseModel):
    id: str
    definition: str


class VectorFactorScore(BaseModel):
    vector: str
    factor: str
    score: float = Field(ge=0, le=100)


class CityFeature(BaseModel):
    name: str
    vector: str
    factor: str
    value: float = Field(ge=0, le=1)
    summary: str
    source: str = "synthetic_test_fixture"


class CityFeatureSet(BaseModel):
    profile_id: str
    display_name: str
    source_type: str = "synthetic_test_fixture"
    fixture_only: bool = True
    not_representative: bool = True
    provenance: str
    features: list[CityFeature]


class CitySignatureInput(BaseModel):
    city_profile: str
    feature_set: CityFeatureSet


class VanguardFactorScore(BaseModel):
    factor: str
    score: float = Field(ge=0, le=100)
    weight: float = Field(ge=0)
    feature_count: int = Field(ge=0)
    source_status: str = "synthetic"


class VectorScore(BaseModel):
    vector: str
    score: float = Field(ge=0, le=100)
    factors: dict[str, float]


class ExplanationDriver(BaseModel):
    vector: str
    factor: str
    driver: str
    score: float = Field(ge=0, le=100)
    summary: str


class DataGap(BaseModel):
    vector: str
    factor: str
    gap: str
    impact: str


class SourceFamilyCoverage(BaseModel):
    expected_source_families: list[str]
    source_families_present: list[str]
    source_families_missing: list[str]
    coverage_ratio: float = Field(ge=0, le=1)


class FeatureFamilyCoverage(BaseModel):
    expected_feature_families: list[str]
    observed_feature_families: list[str]
    missing_feature_families: list[str]
    coverage_ratio: float = Field(ge=0, le=1)


class CoverageAssessment(BaseModel):
    observed_feature_count: int = Field(ge=0)
    expected_feature_families: list[str]
    observed_feature_families: list[str]
    missing_feature_families: list[str]
    source_families_present: list[str]
    source_families_missing: list[str]
    geographic_scope_note: str
    coverage_ratio: float = Field(ge=0, le=1)
    coverage_confidence_cap: str
    dampening_factor: float = Field(ge=0, le=1)
    dampening_reason: str


class ScoreDampeningMetadata(BaseModel):
    raw_observed_score: float = Field(ge=0, le=100)
    coverage_adjusted_score: float = Field(ge=0, le=100)
    final_score: float = Field(ge=0, le=100)
    dampening_factor: float = Field(ge=0, le=1)
    dampening_reason: str


class CoverageAdjustedScore(BaseModel):
    vector: str
    raw_observed_score: float = Field(ge=0, le=100)
    coverage_adjusted_score: float = Field(ge=0, le=100)
    final_score: float = Field(ge=0, le=100)
    dampening_factor: float = Field(ge=0, le=1)
    dampening_reason: str
    factor_breakdown: dict[str, VanguardFactorScore]
    data_gaps: list[DataGap] = Field(default_factory=list)


class H3IndexedFeatureObservation(BaseModel):
    feature_name: str
    source_family: str
    source_provenance: str
    provenance_ref: str
    h3_resolution: int = Field(ge=0, le=15)
    h3_cell: str | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    geometry_type: str | None = None
    geometry_handling: str
    limitations: list[str] = Field(default_factory=list)


class H3CellFeatureSummary(BaseModel):
    h3_resolution: int = Field(ge=0, le=15)
    h3_cell: str
    feature_names: list[str]
    feature_counts: dict[str, int]
    source_families_present: list[str]
    provenance_refs: list[str]
    data_gaps: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)


class H3GridRunMetadata(BaseModel):
    h3_resolution: int = Field(ge=0, le=15)
    sample_layout_type: str
    source_families_present: list[str]
    indexed_observation_count: int = Field(ge=0)
    non_spatial_observation_count: int = Field(ge=0)
    h3_cell_count: int = Field(ge=0)
    not_live_fetched: bool = True


class SpatialIndexingResult(BaseModel):
    sample_path: str
    sample_layout_type: str
    source_families_present: list[str]
    h3_resolution: int = Field(ge=0, le=15)
    indexed_observations: list[H3IndexedFeatureObservation]
    non_spatial_observations: list[H3IndexedFeatureObservation]
    cell_summaries: list[H3CellFeatureSummary]
    run_metadata: H3GridRunMetadata
    data_gaps: list[DataGap]
    limitations: list[str]
    provenance: dict[str, Any]
    not_live_fetched: bool = True


class PointRadiusInput(BaseModel):
    query_lat: float = Field(ge=-90, le=90)
    query_lon: float = Field(ge=-180, le=180)
    radius_m: float = Field(gt=0)
    h3_resolution: int = Field(ge=0, le=15)


class NearbyFeatureObservation(BaseModel):
    feature_name: str
    source_family: str
    source_provenance: str
    provenance_ref: str
    h3_cell: str | None = None
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    distance_m: float = Field(ge=0)
    geometry_handling: str
    limitations: list[str] = Field(default_factory=list)


class PointRadiusQueryResult(BaseModel):
    query_lat: float = Field(ge=-90, le=90)
    query_lon: float = Field(ge=-180, le=180)
    radius_m: float = Field(gt=0)
    h3_resolution: int = Field(ge=0, le=15)
    sample_path: str
    sample_layout_type: str
    source_families_present: list[str]
    nearby_observation_count: int = Field(ge=0)
    non_spatial_observation_count: int = Field(ge=0)
    selected_source_families: list[str]
    selected_features: dict[str, int]
    nearby_observations: list[NearbyFeatureObservation]
    non_spatial_observations: list[H3IndexedFeatureObservation]
    data_gaps: list[DataGap]
    limitations: list[str]
    provenance_refs: list[str]


class PointRadiusSignatureResult(BaseModel):
    query: PointRadiusInput
    query_result: PointRadiusQueryResult
    vectors: dict[str, Any]
    confidence: str
    confidence_assessment: dict[str, Any]
    coverage_assessment: CoverageAssessment
    source_family_coverage: SourceFamilyCoverage
    feature_family_coverage: FeatureFamilyCoverage
    vanguard_factor_breakdown: dict[str, Any]
    spatial_coverage_summary: dict[str, Any]
    data_gaps: list[DataGap]
    limitations: list[str]
    provenance: dict[str, Any]
    no_coverage_claim: bool = True
    not_live_fetched: bool = True


class H3CellCoverageSummary(BaseModel):
    h3_resolution: int = Field(ge=0, le=15)
    h3_cell: str
    observation_count: int = Field(ge=0)
    source_families_present: list[str]
    source_families_missing: list[str]
    feature_families_present: list[str]
    feature_families_missing: list[str]
    coverage_ratio: float = Field(ge=0, le=1)
    dampening_factor: float = Field(ge=0, le=1)
    dampening_reason: str
    sparse_cell: bool
    single_source_cell: bool
    non_spatial_context_count: int = Field(ge=0)
    non_spatial_used_for_scoring: bool = False


class H3CellSignatureResult(BaseModel):
    h3_resolution: int = Field(ge=0, le=15)
    h3_cell: str
    observation_count: int = Field(ge=0)
    source_families_present: list[str]
    feature_families_present: list[str]
    feature_counts: dict[str, int]
    raw_observed_scores: dict[str, float]
    final_scores: dict[str, float]
    vectors: dict[str, Any]
    confidence: str
    confidence_assessment: dict[str, Any]
    coverage_summary: H3CellCoverageSummary
    coverage_assessment: CoverageAssessment
    source_family_coverage: SourceFamilyCoverage
    feature_family_coverage: FeatureFamilyCoverage
    vanguard_factor_breakdown: dict[str, Any]
    data_gaps: list[DataGap]
    limitations: list[str]
    provenance_refs: list[str]
    provenance: dict[str, Any]
    no_coverage_claim: bool = True
    not_live_fetched: bool = True


class H3CellScoringRun(BaseModel):
    sample_path: str
    sample_layout_type: str
    h3_resolution: int = Field(ge=0, le=15)
    requested_h3_cell: str | None = None
    scored_cell_count: int = Field(ge=0)
    indexed_observation_count: int = Field(ge=0)
    non_spatial_context_count: int = Field(ge=0)
    source_families_present: list[str]
    no_coverage_claim: bool = True
    not_live_fetched: bool = True


class H3CellScoreCollection(BaseModel):
    sample_path: str
    sample_layout_type: str
    h3_resolution: int = Field(ge=0, le=15)
    scored_cell_count: int = Field(ge=0)
    cell_signatures: list[H3CellSignatureResult]
    run_metadata: H3CellScoringRun
    data_gaps: list[DataGap]
    limitations: list[str]
    provenance: dict[str, Any]
    no_coverage_claim: bool = True
    not_live_fetched: bool = True


class RoutePoint(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class RouteInput(BaseModel):
    route_id: str
    route_name: str | None = None
    points: list[RoutePoint] = Field(min_length=2)


class RouteSegment(BaseModel):
    segment_index: int = Field(ge=0)
    start: RoutePoint
    end: RoutePoint
    distance_m: float = Field(ge=0)
    sampled_points: list[RoutePoint]
    traversed_h3_cells: list[str]


class RouteCellCoverage(BaseModel):
    h3_resolution: int = Field(ge=0, le=15)
    traversed_h3_cells: list[str]
    scored_h3_cells: list[str]
    cells_without_observations: list[str]
    nearby_observation_count: int = Field(ge=0)
    non_spatial_context_count: int = Field(ge=0)
    source_families_present: list[str]
    feature_families_present: list[str]
    sparse_segment_count: int = Field(ge=0)
    single_source_segment_count: int = Field(ge=0)
    aggregation_rule: str
    non_spatial_used_for_scoring: bool = False


class RouteSegmentExposure(BaseModel):
    segment_index: int = Field(ge=0)
    start: RoutePoint
    end: RoutePoint
    distance_m: float = Field(ge=0)
    traversed_h3_cells: list[str]
    scored_h3_cells: list[str]
    nearby_observation_count: int = Field(ge=0)
    source_families_present: list[str]
    feature_families_present: list[str]
    raw_observed_scores: dict[str, float]
    final_scores: dict[str, float]
    peak_h3_cells_by_vector: dict[str, str | None]
    sparse_segment: bool
    single_source_segment: bool
    data_gaps: list[DataGap]
    provenance_refs: list[str]
    limitations: list[str]


class RouteScoringRunMetadata(BaseModel):
    sample_path: str
    sample_layout_type: str
    route_id: str
    route_name: str | None = None
    h3_resolution: int = Field(ge=0, le=15)
    buffer_radius_m: float = Field(gt=0)
    route_point_count: int = Field(ge=2)
    segment_count: int = Field(ge=1)
    traversed_h3_cell_count: int = Field(ge=0)
    scored_h3_cell_count: int = Field(ge=0)
    nearby_observation_count: int = Field(ge=0)
    non_spatial_context_count: int = Field(ge=0)
    aggregation_rule: str
    no_coverage_claim: bool = True
    not_live_fetched: bool = True


class RouteExposureResult(BaseModel):
    route_id: str
    route_name: str | None = None
    route_points: list[RoutePoint]
    h3_resolution: int = Field(ge=0, le=15)
    buffer_radius_m: float = Field(gt=0)
    traversed_h3_cells: list[str]
    nearby_observation_count: int = Field(ge=0)
    non_spatial_context_count: int = Field(ge=0)
    source_families_present: list[str]
    feature_families_present: list[str]
    raw_observed_scores: dict[str, float]
    final_scores: dict[str, float]
    vectors: dict[str, Any]
    vanguard_factor_breakdown: dict[str, Any]
    confidence: str
    confidence_assessment: dict[str, Any]
    route_cell_coverage: RouteCellCoverage
    segment_exposures: list[RouteSegmentExposure]
    peak_h3_cells_by_vector: dict[str, str | None]
    top_contributing_h3_cells: list[dict[str, Any]]
    top_drivers: list[dict[str, Any]]
    data_gaps: list[DataGap]
    limitations: list[str]
    provenance_refs: list[str]
    provenance: dict[str, Any]
    run_metadata: RouteScoringRunMetadata
    no_coverage_claim: bool = True
    not_live_fetched: bool = True


class VectorSignatureScore(BaseModel):
    vector: str
    score: float = Field(ge=0, le=100)
    raw_observed_score: float | None = Field(default=None, ge=0, le=100)
    coverage_adjusted_score: float | None = Field(default=None, ge=0, le=100)
    final_score: float | None = Field(default=None, ge=0, le=100)
    dampening_factor: float | None = Field(default=None, ge=0, le=1)
    dampening_reason: str | None = None
    factors: dict[str, VanguardFactorScore]
    factor_breakdown: dict[str, VanguardFactorScore] | None = None
    data_gaps: list[DataGap] = Field(default_factory=list)
    drivers: list[ExplanationDriver] = Field(default_factory=list)


class ModelRunMetadata(BaseModel):
    model_version: str
    timestamp: str
    input_profile: str
    scoring_method: str


class SignatureScore(BaseModel):
    location: str
    radius_m: int | None = Field(default=None, ge=0)
    vectors: dict[str, VectorScore]
    confidence: str


class CitySignatureResult(BaseModel):
    city_profile: str
    display_name: str
    data_status: str
    not_for_model_validation: bool
    vectors: dict[str, VectorSignatureScore]
    confidence: str
    data_gaps: list[DataGap]
    top_drivers: list[ExplanationDriver]
    model_run: ModelRunMetadata


def validate_vector(vector: str) -> str:
    if vector not in UTS_VECTORS:
        raise ValueError(f"Unknown UTS vector: {vector}")
    return vector


def validate_factor(factor: str) -> str:
    if factor not in VANGUARD_FACTORS:
        raise ValueError(f"Unknown VANGUARD factor: {factor}")
    return factor
