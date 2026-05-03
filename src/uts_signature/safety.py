"""Simple scope keyword checks for public defensive analytic boundaries."""

from __future__ import annotations

DISALLOWED_TERMS: tuple[str, ...] = (
    "exploit guidance",
    "surveillance evasion",
    "collection tasking",
    "bypass surveillance",
    "defeat surveillance",
    "credential theft",
    "stalking",
    "targeting individuals",
)


def flag_disallowed_scope(text: str) -> list[str]:
    lowered = text.lower()
    return [term for term in DISALLOWED_TERMS if term in lowered]
