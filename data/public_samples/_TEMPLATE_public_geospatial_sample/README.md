# Public Geospatial Sample Template

Copy this directory when adding an externally obtained public OSM/Overture-style export.

This template does not contain synthetic content or real city data. Place raw files in `raw/`
only after source license, attribution, personal-data risk, and public-repo safety review.

Required workflow:

1. Obtain the public geospatial file outside this repository.
2. Complete `source_manifest.yaml`.
3. Add the raw file path under `raw_files`.
4. Run `uts-signature sources import-report --sample-path <sample-path> --pretty`.
5. Run `uts-signature sources checksum --sample-path <sample-path> --pretty`.
6. Add checksum values to `raw_file_checksums`.
7. Re-run the import report before feature extraction or scoring.

No command in this workflow fetches live data.
