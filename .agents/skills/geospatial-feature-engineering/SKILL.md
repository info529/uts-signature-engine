---
name: geospatial-feature-engineering
description: Use for public-safe geospatial schemas, transforms, fixtures, and spatial feature work.
---

name: geospatial-feature-engineering
description: Build public-safe geospatial feature schemas and transforms.
when to use: Use for city, point-radius, OSM, Overture, H3, or spatial feature work.
workflow: Read data policies, model assumptions, and phase registry. Use synthetic or approved public data. Document provenance and blind spots.
files to inspect: src/uts_signature/geocode.py, src/uts_signature/h3_grid.py, src/uts_signature/osm_features.py, src/uts_signature/feature_engineering.py, data/samples/*
outputs: Feature schemas, transforms, fixtures, tests, data documentation.
validation checklist: No live API calls unless approved; no protected scraping; tests use synthetic fixtures.
public-repo checks: No private locations, personal data, or non-public datasets.
