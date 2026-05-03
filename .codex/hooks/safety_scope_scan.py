#!/usr/bin/env python3
"""Flag likely out-of-scope offensive or evasion language."""

from __future__ import annotations

import re
import sys

TERMS = [
    "exploit instructions",
    "surveillance evasion",
    "collection tasking",
    "credential theft",
    "bypass surveillance",
    "defeat surveillance",
    "target this person",
    "stalk",
]


def main() -> int:
    content = sys.stdin.read().lower()
    for term in TERMS:
        if re.search(rf"\b{re.escape(term)}\b", content):
            print(f"Safety scope warning: {term}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
