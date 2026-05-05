#!/usr/bin/env python3
"""Conservative public-repo hygiene scanner."""

from __future__ import annotations

import re
import sys

PATTERNS = [
    r"-----BEGIN .*PRIVATE KEY-----",
    r"(?i)\bclassified\b|\btop secret\b|\bsecret//",
    r"(?i)\bproprietary dataset\b|\bnon-public dataset\b",
    r"(?i)\bprivate individual\b|\bhome address\b",
    r"(?i)\b(api[_-]?key|password|token)\b\s*[:=]",
]


def main() -> int:
    content = sys.stdin.read()
    for pattern in PATTERNS:
        if re.search(pattern, content):
            print(
                "Public-repo hygiene warning: sensitive-looking content detected.",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
