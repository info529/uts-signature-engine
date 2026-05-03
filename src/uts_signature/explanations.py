"""Placeholder explanation driver helpers."""

from __future__ import annotations

from collections.abc import Iterable, Mapping


def top_drivers(
    features: Iterable[Mapping[str, object]],
    limit: int = 3,
) -> list[dict[str, object]]:
    """Return simple public-safe drivers from supplied feature indicators."""
    drivers = []
    for feature in features:
        vector = str(feature.get("vector", "unknown"))
        factor = str(feature.get("factor", "unknown"))
        name = str(feature.get("name", "synthetic feature"))
        value = float(feature.get("value", 0.0))
        drivers.append(
            {
                "vector": vector,
                "factor": factor,
                "driver": name,
                "value": value,
                "summary": f"{name} contributes to {vector} through {factor}.",
            }
        )
    drivers.sort(key=lambda item: float(item["value"]), reverse=True)
    return drivers[:limit]
