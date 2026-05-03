#!/usr/bin/env python3
"""Warn when changed files appear outside the active phase scope."""

from __future__ import annotations

import subprocess
import sys

PHASE_00_ALLOWED_PREFIXES = (
    ".codex/",
    ".agents/",
    ".github/",
    "configs/",
    "data/",
    "docs/",
    "notebooks/",
    "outputs/",
    "src/",
    "tests/",
)
PHASE_00_ALLOWED_FILES = {
    ".env.example",
    ".gitignore",
    "AGENTS.md",
    "CODEX.md",
    "CODE_OF_CONDUCT.md",
    "CITATION.cff",
    "CONTRIBUTING.md",
    "LICENSE",
    "README.md",
    "SECURITY.md",
    "pre-commit-config.yaml",
    "pyproject.toml",
}


def main() -> int:
    result = subprocess.run(
        ["git", "status", "--short"],
        check=False,
        capture_output=True,
        text=True,
    )
    changed = [line[3:] for line in result.stdout.splitlines() if len(line) > 3]
    outside = [
        path
        for path in changed
        if path not in PHASE_00_ALLOWED_FILES
        and not path.startswith(PHASE_00_ALLOWED_PREFIXES)
    ]
    if outside:
        print(
            f"Phase scope warning: changed files outside phase 00 scope: {outside}",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
