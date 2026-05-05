"""Public repository hygiene checks."""

from __future__ import annotations

import re

HYGIENE_PATTERNS: dict[str, str] = {
    "private_key": r"-----BEGIN .*PRIVATE KEY-----",
    "aws_access_key": r"\bAKIA[0-9A-Z]{16}\b",
    "secret_assignment": r"(?i)\b(api[_-]?key|password|token|secret)\b\s*[:=]",
    "classified_marking": r"(?i)\b(top secret|secret//|classified)\b",
    "non_public_data": r"(?i)\b(non-public dataset|proprietary dataset|protected dataset)\b",
}


def flag_public_repo_hygiene(text: str) -> list[str]:
    return [name for name, pattern in HYGIENE_PATTERNS.items() if re.search(pattern, text)]
