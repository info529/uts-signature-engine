"""Checksum helpers for local public-source sample files."""

from __future__ import annotations

import hashlib
from pathlib import Path


def compute_sha256(path: Path) -> str:
    """Compute a SHA-256 checksum for a local file."""
    digest = hashlib.sha256()
    with path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compute_raw_file_checksums(sample_path: Path, raw_files: list[Path]) -> dict[str, str]:
    """Compute checksums keyed by sample-relative raw file path."""
    return {
        raw_file.relative_to(sample_path).as_posix(): compute_sha256(raw_file)
        for raw_file in sorted(raw_files)
    }


def verify_raw_file_checksums(
    sample_path: Path,
    declared_checksums: dict[str, str],
) -> list[str]:
    """Return checksum mismatch messages for declared files."""
    mismatches: list[str] = []
    for relative_path, expected in sorted(declared_checksums.items()):
        raw_file = sample_path / relative_path
        if not raw_file.exists():
            mismatches.append(f"{relative_path}: file missing for checksum validation")
            continue
        actual = compute_sha256(raw_file)
        if actual != expected:
            mismatches.append(
                f"{relative_path}: checksum mismatch expected {expected} got {actual}"
            )
    return mismatches
