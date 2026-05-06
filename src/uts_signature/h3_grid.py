"""Small H3 wrapper for public-safe spatial aggregation."""

from __future__ import annotations

import h3

MIN_H3_RESOLUTION = 0
MAX_H3_RESOLUTION = 15


class H3GridError(ValueError):
    """Raised when H3 grid parameters are invalid."""


def validate_h3_resolution(resolution: int) -> int:
    """Validate an H3 resolution supported by the upstream H3 library."""
    if not isinstance(resolution, int):
        raise H3GridError("H3 resolution must be an integer.")
    if resolution < MIN_H3_RESOLUTION or resolution > MAX_H3_RESOLUTION:
        raise H3GridError(
            f"H3 resolution must be between {MIN_H3_RESOLUTION} and "
            f"{MAX_H3_RESOLUTION}; got {resolution}."
        )
    return resolution


def lat_lon_to_h3_cell(latitude: float, longitude: float, resolution: int) -> str:
    """Convert a latitude/longitude point to an H3 cell id."""
    validate_h3_resolution(resolution)
    if latitude < -90 or latitude > 90:
        raise H3GridError(f"Latitude must be between -90 and 90; got {latitude}.")
    if longitude < -180 or longitude > 180:
        raise H3GridError(f"Longitude must be between -180 and 180; got {longitude}.")
    return str(h3.latlng_to_cell(latitude, longitude, resolution))


def is_valid_h3_cell(cell: str) -> bool:
    """Return whether a string is a valid H3 cell id."""
    return bool(h3.is_valid_cell(cell))
