# OSM / Overture Public Sample Format Fixture

This directory demonstrates the required local file-backed sample layout for future OpenStreetMap or Overture-derived public samples.

The GeoJSON file is a tiny hand-curated public-sample format fixture. It does not represent a real city, real surveillance coverage, model validation data, or evidence for scoring weights. It exists only to test manifest validation, local file loading, feature extraction, provenance propagation, and CLI behavior.

No live fetching is implemented. Any future real public sample must include a valid `source_manifest.yaml`, attribution and license fields, raw-file declarations, and checksums. It must satisfy repository data-source governance before commit.
