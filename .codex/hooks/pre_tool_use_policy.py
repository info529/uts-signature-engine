#!/usr/bin/env python3
"""Conservative pre-tool guard for destructive shell patterns."""

from __future__ import annotations

import re
import sys

BLOCK_PATTERNS = [
    r"\brm\s+-rf\s+/",
    r"\brm\s+-rf\s+\.git\b",
    r"\brm\s+-rf\s+(src|tests|docs|\.codex|\.agents)\b",
    r"\bgit\s+push\b.*\s--force\b",
    r"\bgit\s+reset\s+--hard\b",
]


def main() -> int:
    content = sys.stdin.read()
    for pattern in BLOCK_PATTERNS:
        if re.search(pattern, content):
            print(f"Blocked destructive pattern: {pattern}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
