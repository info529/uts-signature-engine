# Add a Public Geospatial Sample

This guide describes the Phase 04 offline workflow for adding an externally obtained public OSM/Overture-style sample. It does not enable live fetching.

## Scope

Use this workflow only for public geospatial files that can be stored or processed in this public repository under documented license and attribution terms. Do not add personal data, protected data, scraped protected-system data, private facility records, sensitive operational examples, or files that claim real surveillance coverage.

Synthetic fixtures remain quarantined under `data/samples/test_fixtures/` and must not be used as model evidence.

## Obtain the File Outside the Repo

Export or download the public file outside this repository using the source's normal public access method. For OSM or Overture-style data, keep only public, non-sensitive feature fields needed for coarse city-level feature extraction.

Record:

- source URL
- license or terms
- attribution text
- retrieval method
- retrieval date
- retrieval tool
- retrieval query or non-sensitive area summary
- transformation notes
- limitations

Do not add live API keys, credentials, or download scripts that fetch data.

## Create the Sample Directory

```bash
uts-signature sources init-sample --sample-id my_public_city_sample --pretty
```

This creates:

```text
data/public_samples/my_public_city_sample/
  README.md
  source_manifest.yaml
  raw/
    .gitkeep
  processed/
    .gitkeep
```

You can also copy `data/public_samples/_TEMPLATE_public_geospatial_sample/`.

## Multi-Source Layout

Use the multi-source layout when one public sample combines multiple governed source families:

```text
data/public_samples/my_public_multi_source_sample/
  README.md
  sample_manifest.yaml
  sources/
    osm_overture/
      source_manifest.yaml
      raw/
      processed/
    gtfs/
      source_manifest.yaml
      raw/
      processed/
    city_open_data/
      source_manifest.yaml
      raw/
      processed/
  processed/
```

The top-level `sample_manifest.yaml` describes the combined sample, geographic scope, included source families, and limitations. Each source family still requires its own complete `source_manifest.yaml`. Raw files must be declared by the source-family manifest that owns them.

For `city_open_data`, add `dataset_type` to the source-family manifest. Supported values are `traffic_sensors`, `public_camera_metadata`, `public_wifi_assets`, `parking_or_toll_assets`, `public_facilities`, `civic_infrastructure`, and `unknown_public_assets`.

## Complete the Manifest

Edit `source_manifest.yaml` before scoring. Required governance fields include source identity, public URL, license or terms, license status, attribution requirements, retrieval metadata, public-repo safety status, personal-data risk, transformation notes, limitations, raw file declarations, and redistribution notes.

If `include_in_public_repo` is true, `license_or_terms_status` must be `known`. If `attribution_required` is true, `attribution_text` must be present.

## Add Raw Files

Place externally obtained public files under `raw/`, then list every raw file in `raw_files`.

Example:

```yaml
raw_files:
  - raw/my_public_export.geojson
```

Unlisted raw files are rejected by the import report and sample loader.

## Validate and Compute Checksums

Run:

```bash
uts-signature sources import-report --sample-path data/public_samples/my_public_city_sample --pretty
uts-signature sources checksum --sample-path data/public_samples/my_public_city_sample --pretty
uts-signature public-sample inspect --sample-path data/public_samples/my_public_city_sample --pretty
uts-signature sources validate-city-open-data --sample-path data/public_samples/my_public_city_sample --pretty
```

Copy the SHA-256 values into `raw_file_checksums`, then re-run the import report. Checksum mismatches are rejected.

## Extract Features and Score

After the import report is valid:

```bash
uts-signature public-sample extract-features --sample-path data/public_samples/my_public_city_sample --pretty
uts-signature public-sample score --sample-path data/public_samples/my_public_city_sample --pretty
```

Missing feature families become data gaps, not zero exposure. A valid manifest and checksum do not make a sample complete, representative, or high-confidence.

For multi-source samples, `public-sample inspect` reports `single_source` or `multi_source`, detected source families, source manifests, per-source import reports, undeclared and missing raw files, public-repo/license safety status, and score readiness.

## Aggregation Rules

Composition preserves source-specific observations before scoring. Count-like observations are summed only when units are compatible, indicator observations use max, densities stay source-specific unless a compatible area denominator is available, and conflicts emit warnings. Missing source families are data gaps, not low exposure evidence. RADR/fusion remains dampened unless multiple source families provide corroborating evidence.

## Why This Avoids Synthetic Contamination

The import workflow keeps test fixtures separate from public samples. Synthetic fixture scoring remains marked test-only, while public samples require provenance, license, attribution, raw-file declarations, and checksums before scoring.

## Why Live Fetching Is Disabled

Live fetching is not enabled because source terms, rate limits, retention assumptions, transformations, and public-repo safety review must be handled before automated retrieval. Phase 04 proves the governed file-backed path first.

## GTFS Review

Do not add a real GTFS feed until feed-specific license or terms, attribution, redistribution, checksums, and public-repo safety status are reviewed. GTFS fixtures under `tests/fixtures/` are test-only and must not be used as model evidence.

## City Open Data Review

Do not add real municipal datasets until dataset-specific license, redistribution, privacy, field, and public-repo safety review is complete. Public camera metadata means published asset metadata only, not camera/feed access or capability. Traffic sensors, public Wi-Fi, parking/toll assets, facilities, and civic infrastructure datasets are coverage proxies with source-specific limitations. Records with personal-data-like fields must be rejected or stripped before feature observation.
