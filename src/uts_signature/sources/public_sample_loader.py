"""Load local public-source samples after manifest validation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from uts_signature.sources.checksums import verify_raw_file_checksums
from uts_signature.sources.manifest import (
    ManifestValidationError,
    SourceManifest,
    load_manifest,
)


@dataclass(frozen=True)
class PublicSample:
    sample_path: Path
    manifest: SourceManifest
    raw_files: tuple[Path, ...]


def load_public_sample(sample_path: Path) -> PublicSample:
    """Load a local public sample directory without network access."""
    manifest_path = sample_path / "source_manifest.yaml"
    manifest = load_manifest(manifest_path)
    raw_dir = sample_path / "raw"
    if not raw_dir.exists():
        raise ManifestValidationError(f"Missing raw directory: {raw_dir}")

    declared = {sample_path / raw_file for raw_file in manifest.raw_files}
    actual = {
        path
        for path in raw_dir.rglob("*")
        if path.is_file() and path.name != ".gitkeep"
    }
    undeclared = sorted(actual - declared)
    if undeclared:
        names = ", ".join(path.relative_to(sample_path).as_posix() for path in undeclared)
        raise ManifestValidationError(f"Raw files not declared in manifest: {names}")

    missing = sorted(path for path in declared if not path.exists())
    if missing:
        names = ", ".join(path.relative_to(sample_path).as_posix() for path in missing)
        raise ManifestValidationError(f"Declared raw files missing: {names}")

    checksum_errors = verify_raw_file_checksums(sample_path, manifest.raw_file_checksums)
    if checksum_errors:
        raise ManifestValidationError("; ".join(checksum_errors))

    return PublicSample(
        sample_path=sample_path,
        manifest=manifest,
        raw_files=tuple(sorted(declared)),
    )
