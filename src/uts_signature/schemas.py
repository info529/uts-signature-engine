"""Core public-safe schemas for placeholder UTS scoring."""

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


class VectorScore(BaseModel):
    vector: str
    score: float = Field(ge=0, le=100)
    factors: dict[str, float]


class SignatureScore(BaseModel):
    location: str
    radius_m: int | None = Field(default=None, ge=0)
    vectors: dict[str, VectorScore]
    confidence: str


def validate_vector(vector: str) -> str:
    if vector not in UTS_VECTORS:
        raise ValueError(f"Unknown UTS vector: {vector}")
    return vector


def validate_factor(factor: str) -> str:
    if factor not in VANGUARD_FACTORS:
        raise ValueError(f"Unknown VANGUARD factor: {factor}")
    return factor
