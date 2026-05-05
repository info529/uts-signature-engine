"""Core public-safe schemas for UTS city baseline scoring."""

from __future__ import annotations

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


class VectorSignatureScore(BaseModel):
    vector: str
    score: float = Field(ge=0, le=100)
    factors: dict[str, VanguardFactorScore]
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
