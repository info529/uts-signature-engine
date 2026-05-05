#!/usr/bin/env python3
"""Scan prompt or tool content for obvious secrets."""

from __future__ import annotations

import re
import sys

SECRET_PATTERNS = [
    r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"(?i)\b(api[_-]?key|secret|token|password)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}",
    r"(?m)^[A-Z0-9_]+=(?!development|test|example)[^\s#]{12,}$",
]


def main() -> int:
    content = sys.stdin.read()
    for pattern in SECRET_PATTERNS:
        if re.search(pattern, content):
            print("Potential secret detected. Remove secrets before continuing.", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
