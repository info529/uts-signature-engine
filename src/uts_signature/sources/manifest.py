"""Source manifest validation for local public samples."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator

REQUIRED_MANIFEST_FIELDS: tuple[str, ...] = (
    "source_id",
    "source_name",
    "source_family",
    "public_url",
    "license_or_terms",
    "license_or_terms_status",
    "retrieval_method",
    "retrieval_date",
    "geographic_scope",
    "source_type",
    "public_repo_safe",
    "personal_data_risk",
    "transformation_notes",
    "limitations",
    "raw_files",
    "processed_outputs_allowed",
    "attribution_required",
    "source_license_name",
    "downloaded_by",
    "retrieval_tool",
    "retrieval_query_or_area",
    "raw_file_checksums",
    "include_in_public_repo",
    "redistribution_notes",
    "derived_outputs_license_notes",
)

SURVEILLANCE_COVERAGE_CLAIM_TERMS: tuple[str, ...] = (
    "real surveillance coverage",
    "surveillance coverage claim",
    "represents surveillance coverage",
)


class ManifestValidationError(ValueError):
    """Raised when a public-source manifest fails validation."""


class SourceManifest(BaseModel):
    source_id: str
    source_name: str
    source_family: str
    public_url: str
    license_or_terms: str
    license_or_terms_status: str
    retrieval_method: str
    retrieval_date: str
    geographic_scope: str
    source_type: str
    public_repo_safe: str
    personal_data_risk: str
    transformation_notes: list[str]
    limitations: list[str]
    raw_files: list[str] = Field(min_length=1)
    processed_outputs_allowed: bool
    attribution_required: bool
    attribution_text: str | None = None
    source_license_name: str
    source_license_url: str | None = None
    source_terms_url: str | None = None
    downloaded_by: str
    retrieval_tool: str
    retrieval_query_or_area: str
    raw_file_checksums: dict[str, str] = Field(default_factory=dict)
    include_in_public_repo: bool
    redistribution_notes: str
    derived_outputs_license_notes: str

    @field_validator("retrieval_date", mode="before")
    @classmethod
    def retrieval_date_as_string(cls, value: object) -> str:
        return str(value)

    @field_validator("public_repo_safe")
    @classmethod
    def public_repo_safe_must_be_yes(cls, value: str) -> str:
        if value != "yes":
            raise ValueError("public_repo_safe must be yes")
        return value

    @field_validator("personal_data_risk")
    @classmethod
    def personal_data_risk_must_not_be_high(cls, value: str) -> str:
        if value == "high":
            raise ValueError("personal_data_risk high is not allowed")
        return value

    @field_validator("source_type")
    @classmethod
    def source_type_must_not_be_synthetic_fixture(cls, value: str) -> str:
        if value == "synthetic_test_fixture":
            raise ValueError("synthetic_test_fixture is not a public sample source_type")
        return value

    @field_validator("license_or_terms_status")
    @classmethod
    def license_status_must_be_known_or_reviewed(cls, value: str) -> str:
        if value == "unknown":
            raise ValueError("license_or_terms_status unknown is not allowed")
        return value

    @model_validator(mode="after")
    def validate_public_sample_governance(self) -> SourceManifest:
        if self.include_in_public_repo and self.license_or_terms_status != "known":
            raise ValueError(
                "include_in_public_repo true requires license_or_terms_status known"
            )
        if self.attribution_required and not (self.attribution_text or "").strip():
            raise ValueError("attribution_text is required when attribution_required is true")
        raw_file_set = set(self.raw_files)
        extra_checksum_files = set(self.raw_file_checksums) - raw_file_set
        if extra_checksum_files:
            names = ", ".join(sorted(extra_checksum_files))
            raise ValueError(f"raw_file_checksums contains undeclared raw files: {names}")
        text_fields = [
            self.source_name,
            self.license_or_terms,
            self.retrieval_method,
            self.geographic_scope,
            self.redistribution_notes,
            self.derived_outputs_license_notes,
            *(self.transformation_notes or []),
            *(self.limitations or []),
        ]
        joined = " ".join(text_fields).lower()
        for term in SURVEILLANCE_COVERAGE_CLAIM_TERMS:
            if term in joined:
                raise ValueError("manifest must not claim real surveillance coverage")
        return self


def load_manifest(path: Path) -> SourceManifest:
    """Load and validate a public-source manifest file."""
    if not path.exists():
        raise ManifestValidationError(f"Missing source manifest: {path}")
    payload = yaml.safe_load(path.read_text()) or {}
    missing = [field for field in REQUIRED_MANIFEST_FIELDS if field not in payload]
    if missing:
        raise ManifestValidationError(f"Manifest missing required fields: {', '.join(missing)}")
    try:
        return SourceManifest.model_validate(payload)
    except ValueError as exc:
        raise ManifestValidationError(str(exc)) from exc


def manifest_metadata(manifest: SourceManifest) -> dict[str, Any]:
    """Return public-safe manifest metadata for outputs."""
    return manifest.model_dump()
