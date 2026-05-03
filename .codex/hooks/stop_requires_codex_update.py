#!/usr/bin/env python3
"""Warn when meaningful work appears to end without CODEX.md changes."""

from __future__ import annotations

import subprocess
import sys


def main() -> int:
    result = subprocess.run(
        ["git", "status", "--short", "--", "CODEX.md"],
        check=False,
        capture_output=True,
        text=True,
    )
    if not result.stdout.strip():
        print(
            "Warning: CODEX.md was not modified. Meaningful tasks require a ledger entry.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
