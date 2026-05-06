"""Offline import workflow for governed public geospatial samples."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from uts_signature.sources.checksums import (
    compute_raw_file_checksums,
    verify_raw_file_checksums,
)
from uts_signature.sources.manifest import (
    ManifestValidationError,
    SourceManifest,
    load_manifest,
)
from uts_signature.sources.provenance import provenance_summary

DEFAULT_PUBLIC_SAMPLE_BASE = Path("data/public_samples")
SAMPLE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")


@dataclass(frozen=True)
class ImportReport:
    sample_path: str
    manifest_valid: bool
    manifest_errors: tuple[str, ...]
    declared_raw_files: tuple[str, ...]
    present_declared_raw_files: tuple[str, ...]
    missing_raw_files: tuple[str, ...]
    undeclared_raw_files: tuple[str, ...]
    raw_file_checksums: dict[str, str]
    checksum_errors: tuple[str, ...]
    suggested_raw_file_checksums: dict[str, str]
    source_status: dict[str, Any]
    public_repo_safety: dict[str, Any]
    not_live_fetched: bool = True

    def as_dict(self) -> dict[str, Any]:
        return {
            "sample_path": self.sample_path,
            "manifest_valid": self.manifest_valid,
            "manifest_errors": list(self.manifest_errors),
            "declared_raw_files": list(self.declared_raw_files),
            "present_declared_raw_files": list(self.present_declared_raw_files),
            "missing_raw_files": list(self.missing_raw_files),
            "undeclared_raw_files": list(self.undeclared_raw_files),
            "raw_file_checksums": self.raw_file_checksums,
            "checksum_errors": list(self.checksum_errors),
            "suggested_raw_file_checksums": self.suggested_raw_file_checksums,
            "source_status": self.source_status,
            "public_repo_safety": self.public_repo_safety,
            "not_live_fetched": self.not_live_fetched,
        }


def _sample_manifest_template(sample_id: str) -> dict[str, Any]:
    return {
        "source_id": sample_id,
        "source_name": "Replace with public source name",
        "source_family": "geospatial_basemap",
        "public_url": "https://example.invalid/public-source",
        "license_or_terms": "Replace with license or source terms summary",
        "license_or_terms_status": "requires_review",
        "source_license_name": "Replace with license name",
        "source_license_url": None,
        "source_terms_url": None,
        "attribution_required": True,
        "attribution_text": "Replace with required attribution text before use",
        "retrieval_method": "External manual download outside this repository",
        "retrieval_date": "YYYY-MM-DD",
        "downloaded_by": "Replace with person or team name",
        "retrieval_tool": "Replace with external tool, export UI, or download method",
        "retrieval_query_or_area": "Replace with non-sensitive area or query summary",
        "geographic_scope": "Replace with public non-sensitive scope",
        "source_type": "public_geospatial_export",
        "public_repo_safe": "requires_review",
        "personal_data_risk": "low",
        "transformation_notes": [
            "Describe filtering, simplification, aggregation, and fields retained."
        ],
        "limitations": [
            "Describe source freshness, coverage limits, missing fields, and uncertainty."
        ],
        "raw_files": [],
        "raw_file_checksums": {},
        "processed_outputs_allowed": False,
        "include_in_public_repo": False,
        "redistribution_notes": "Review source terms before committing raw data.",
        "derived_outputs_license_notes": (
            "Derived outputs may inherit source license and attribution duties."
        ),
    }


def prepare_sample_directory(
    sample_id: str,
    base_path: Path = DEFAULT_PUBLIC_SAMPLE_BASE,
) -> Path:
    """Create a governed public sample directory skeleton without fetching data."""
    if not SAMPLE_ID_PATTERN.match(sample_id):
        raise ValueError("sample_id may contain only letters, numbers, underscores, and hyphens")
    sample_path = base_path / sample_id
    raw_dir = sample_path / "raw"
    processed_dir = sample_path / "processed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    (raw_dir / ".gitkeep").touch(exist_ok=True)
    (processed_dir / ".gitkeep").touch(exist_ok=True)

    readme_path = sample_path / "README.md"
    if not readme_path.exists():
        readme_path.write_text(
            "# Public Geospatial Sample\n\n"
            "Place externally downloaded public OSM/Overture-style files in `raw/` "
            "only after license, attribution, and public-repo safety review. This "
            "directory is initialized without live fetching.\n"
        )
    manifest_path = sample_path / "source_manifest.yaml"
    if not manifest_path.exists():
        manifest_path.write_text(
            yaml.safe_dump(_sample_manifest_template(sample_id), sort_keys=False)
        )
    return sample_path


def _raw_files(sample_path: Path) -> list[Path]:
    raw_dir = sample_path / "raw"
    if not raw_dir.exists():
        return []
    return [
        path
        for path in raw_dir.rglob("*")
        if path.is_file() and path.name != ".gitkeep"
    ]


def _empty_report(sample_path: Path, errors: list[str]) -> ImportReport:
    return ImportReport(
        sample_path=sample_path.as_posix(),
        manifest_valid=False,
        manifest_errors=tuple(errors),
        declared_raw_files=(),
        present_declared_raw_files=(),
        missing_raw_files=(),
        undeclared_raw_files=(),
        raw_file_checksums={},
        checksum_errors=(),
        suggested_raw_file_checksums={},
        source_status={},
        public_repo_safety={
            "public_repo_safe": None,
            "include_in_public_repo": None,
            "license_or_terms_status": None,
            "personal_data_risk": None,
            "safe_to_import": False,
        },
    )


def build_import_report(sample_path: Path) -> ImportReport:
    """Validate a local public sample and summarize import readiness."""
    manifest_path = sample_path / "source_manifest.yaml"
    try:
        manifest = load_manifest(manifest_path)
    except ManifestValidationError as exc:
        return _empty_report(sample_path, [str(exc)])

    raw_files = _raw_files(sample_path)
    actual = {path.relative_to(sample_path).as_posix(): path for path in raw_files}
    declared = set(manifest.raw_files)
    undeclared = sorted(set(actual) - declared)
    missing = sorted(declared - set(actual))
    present = sorted(declared & set(actual))

    checksum_errors = verify_raw_file_checksums(sample_path, manifest.raw_file_checksums)
    declared_paths = [actual[name] for name in present]
    actual_checksums = compute_raw_file_checksums(sample_path, declared_paths)
    manifest_errors: list[str] = []
    if undeclared:
        manifest_errors.append(
            "Raw files not declared in manifest: " + ", ".join(undeclared)
        )
    if missing:
        manifest_errors.append("Declared raw files missing: " + ", ".join(missing))
    manifest_errors.extend(checksum_errors)

    suggested_checksums: dict[str, str] = {}
    if not manifest.raw_file_checksums:
        suggested_checksums = actual_checksums

    public_repo_safety = {
        "public_repo_safe": manifest.public_repo_safe,
        "include_in_public_repo": manifest.include_in_public_repo,
        "license_or_terms_status": manifest.license_or_terms_status,
        "personal_data_risk": manifest.personal_data_risk,
        "safe_to_import": not manifest_errors,
    }
    return ImportReport(
        sample_path=sample_path.as_posix(),
        manifest_valid=not manifest_errors,
        manifest_errors=tuple(manifest_errors),
        declared_raw_files=tuple(sorted(declared)),
        present_declared_raw_files=tuple(present),
        missing_raw_files=tuple(missing),
        undeclared_raw_files=tuple(undeclared),
        raw_file_checksums=actual_checksums,
        checksum_errors=tuple(checksum_errors),
        suggested_raw_file_checksums=suggested_checksums,
        source_status=provenance_summary(manifest),
        public_repo_safety=public_repo_safety,
    )


def validate_import_ready(sample_path: Path) -> SourceManifest:
    """Raise if a local public sample is not import-ready."""
    report = build_import_report(sample_path)
    if not report.manifest_valid:
        raise ManifestValidationError("; ".join(report.manifest_errors))
    return load_manifest(sample_path / "source_manifest.yaml")
