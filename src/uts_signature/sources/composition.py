"""Compose governed single-source and multi-source public samples."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from uts_signature.feature_engineering import (
    ExtractedFeature,
    extract_city_open_data_features,
    extract_gtfs_city_features,
    extract_osm_overture_city_features,
)
from uts_signature.schemas import DataGap
from uts_signature.sources.city_open_data_adapter import (
    CityOpenDataSummary,
    load_city_open_data_files,
)
from uts_signature.sources.gtfs_adapter import GTFSFeedSummary, is_gtfs_path, load_gtfs_feed
from uts_signature.sources.import_workflow import ImportReport, build_import_report
from uts_signature.sources.manifest import (
    ManifestValidationError,
    SourceManifest,
    load_manifest,
    manifest_metadata,
)
from uts_signature.sources.osm_overture_adapter import load_osm_overture_features
from uts_signature.sources.provenance import provenance_summary

SUPPORTED_SOURCE_FAMILIES: tuple[str, ...] = (
    "geospatial_basemap",
    "public_transit",
    "city_open_data",
)

COMPOSITE_SOURCE_FAMILY_ALIASES: tuple[str, ...] = (
    "multi_source_public_sample",
)


@dataclass(frozen=True)
class ComposedSource:
    source_path: Path
    manifest: SourceManifest
    import_report: ImportReport
    raw_files: tuple[Path, ...]
    extracted_features: tuple[ExtractedFeature, ...]
    data_gaps: tuple[DataGap, ...]
    detected_source_families: tuple[str, ...]
    gtfs_summaries: tuple[GTFSFeedSummary, ...] = ()
    city_open_data_summaries: tuple[CityOpenDataSummary, ...] = ()


@dataclass(frozen=True)
class ComposedPublicSample:
    sample_path: Path
    layout_type: str
    sample_manifest: dict[str, Any]
    sources: tuple[ComposedSource, ...]
    extracted_features: tuple[ExtractedFeature, ...]
    aggregated_features: tuple[ExtractedFeature, ...]
    data_gaps: tuple[DataGap, ...]
    aggregation_warnings: tuple[str, ...]
    source_families_present: tuple[str, ...]
    source_families_missing: tuple[str, ...]
    gtfs_summaries: tuple[GTFSFeedSummary, ...]
    city_open_data_summaries: tuple[CityOpenDataSummary, ...]


def detect_sample_layout(sample_path: Path) -> str:
    """Detect whether a public sample uses the legacy or multi-source layout."""
    if (sample_path / "sources").is_dir():
        return "multi_source"
    if (sample_path / "source_manifest.yaml").exists():
        return "single_source"
    raise ManifestValidationError(
        "Public sample must contain source_manifest.yaml or sources/*/source_manifest.yaml"
    )


def _raw_files_recursive(source_path: Path) -> tuple[Path, ...]:
    raw_dir = source_path / "raw"
    if not raw_dir.exists():
        raise ManifestValidationError(f"Missing raw directory: {raw_dir}")
    return tuple(
        sorted(
            path
            for path in raw_dir.rglob("*")
            if path.is_file() and path.name != ".gitkeep"
        )
    )


def _validate_source_raw_files(
    source_path: Path,
    manifest: SourceManifest,
) -> tuple[Path, ...]:
    actual = {
        path.relative_to(source_path).as_posix(): path
        for path in _raw_files_recursive(source_path)
    }
    declared = set(manifest.raw_files)
    undeclared = sorted(set(actual) - declared)
    if undeclared:
        raise ManifestValidationError(
            "Raw files not declared in manifest: " + ", ".join(undeclared)
        )
    missing = sorted(declared - set(actual))
    if missing:
        raise ManifestValidationError(
            "Declared raw files missing: " + ", ".join(missing)
        )
    checksum_errors = build_import_report(source_path).checksum_errors
    if checksum_errors:
        raise ManifestValidationError("; ".join(checksum_errors))
    return tuple(actual[name] for name in sorted(declared))


def _load_sample_manifest(sample_path: Path, layout_type: str) -> dict[str, Any]:
    manifest_path = sample_path / "sample_manifest.yaml"
    if manifest_path.exists():
        payload = yaml.safe_load(manifest_path.read_text()) or {}
    else:
        payload = {}
    payload.setdefault("sample_id", sample_path.name)
    payload.setdefault("layout_type", layout_type)
    payload.setdefault("limitations", [])
    return payload


def _source_dirs(sample_path: Path, layout_type: str) -> tuple[Path, ...]:
    if layout_type == "single_source":
        return (sample_path,)
    source_root = sample_path / "sources"
    source_dirs = tuple(
        sorted(path for path in source_root.iterdir() if path.is_dir())
    )
    if not source_dirs:
        raise ManifestValidationError("Multi-source sample has no source-family directories")
    return source_dirs


def _gtfs_input_paths(raw_files: tuple[Path, ...]) -> tuple[Path, ...]:
    input_paths: set[Path] = set()
    for raw_file in raw_files:
        if raw_file.suffix.lower() == ".zip" and is_gtfs_path(raw_file):
            input_paths.add(raw_file)
            continue
        parent = raw_file.parent
        if is_gtfs_path(parent):
            input_paths.add(parent)
    return tuple(sorted(input_paths))


def _manifest_extra(source_path: Path) -> dict[str, Any]:
    manifest_path = source_path / "source_manifest.yaml"
    return yaml.safe_load(manifest_path.read_text()) or {}


def _extract_source_features(
    source_path: Path,
    manifest: SourceManifest,
    raw_files: tuple[Path, ...],
) -> tuple[
    tuple[ExtractedFeature, ...],
    tuple[DataGap, ...],
    tuple[GTFSFeedSummary, ...],
    tuple[CityOpenDataSummary, ...],
]:
    if manifest.source_family == "geospatial_basemap":
        source_features = load_osm_overture_features(raw_files)
        extracted, gaps = extract_osm_overture_city_features(
            source_features,
            source_id=manifest.source_id,
        )
        return tuple(extracted), tuple(gaps), (), ()

    if manifest.source_family == "public_transit":
        summaries = tuple(
            load_gtfs_feed(path, source_id=manifest.source_id)
            for path in _gtfs_input_paths(raw_files)
        )
        if not summaries:
            raise ManifestValidationError(
                f"No local GTFS static feed found for {source_path}"
            )
        observations = [
            observation
            for summary in summaries
            for observation in summary.feature_observations
        ]
        extracted, gaps = extract_gtfs_city_features(
            observations,
            source_id=manifest.source_id,
        )
        return tuple(extracted), tuple(gaps), summaries, ()

    if manifest.source_family == "city_open_data":
        dataset_type = str(
            _manifest_extra(source_path).get("dataset_type", "unknown_public_assets")
        )
        summary = load_city_open_data_files(
            raw_files,
            source_id=manifest.source_id,
            dataset_type=dataset_type,
        )
        extracted, gaps = extract_city_open_data_features(
            list(summary.feature_observations),
            source_id=manifest.source_id,
        )
        return tuple(extracted), tuple(gaps), (), (summary,)

    if manifest.source_family in COMPOSITE_SOURCE_FAMILY_ALIASES:
        gtfs_inputs = set(_gtfs_input_paths(raw_files))
        gtfs_raw_files = {
            path
            for input_path in gtfs_inputs
            for path in (
                tuple(input_path.rglob("*"))
                if input_path.is_dir()
                else (input_path,)
            )
            if path.is_file()
        }
        osm_files = tuple(path for path in raw_files if path not in gtfs_raw_files)
        extracted: list[ExtractedFeature] = []
        gaps: list[DataGap] = []
        summaries = tuple(
            load_gtfs_feed(path, source_id=manifest.source_id)
            for path in sorted(gtfs_inputs)
        )
        if osm_files:
            source_features = load_osm_overture_features(osm_files)
            osm_extracted, osm_gaps = extract_osm_overture_city_features(
                source_features,
                source_id=manifest.source_id,
            )
            extracted.extend(osm_extracted)
            gaps.extend(osm_gaps)
        if summaries:
            observations = [
                observation
                for summary in summaries
                for observation in summary.feature_observations
            ]
            gtfs_extracted, gtfs_gaps = extract_gtfs_city_features(
                observations,
                source_id=manifest.source_id,
            )
            extracted.extend(gtfs_extracted)
            gaps.extend(gtfs_gaps)
        return tuple(extracted), tuple(gaps), summaries, ()

    raise ManifestValidationError(
        f"Unsupported source_family for composition: {manifest.source_family}"
    )


def _load_composed_source(source_path: Path) -> ComposedSource:
    manifest = load_manifest(source_path / "source_manifest.yaml")
    raw_files = _validate_source_raw_files(source_path, manifest)
    import_report = build_import_report(source_path)
    extracted, gaps, gtfs_summaries, city_open_data_summaries = _extract_source_features(
        source_path,
        manifest,
        raw_files,
    )
    detected_families: list[str] = []
    if manifest.source_family in SUPPORTED_SOURCE_FAMILIES:
        detected_families.append(manifest.source_family)
    if manifest.source_family in COMPOSITE_SOURCE_FAMILY_ALIASES:
        non_gtfs_features = [
            feature
            for feature in extracted
            if not feature.feature_name.startswith("gtfs_")
        ]
        if non_gtfs_features:
            detected_families.append("geospatial_basemap")
        if gtfs_summaries:
            detected_families.append("public_transit")
    if city_open_data_summaries:
        detected_families.append("city_open_data")
    return ComposedSource(
        source_path=source_path,
        manifest=manifest,
        import_report=import_report,
        raw_files=raw_files,
        extracted_features=extracted,
        data_gaps=gaps,
        detected_source_families=tuple(sorted(set(detected_families))),
        gtfs_summaries=gtfs_summaries,
        city_open_data_summaries=city_open_data_summaries,
    )


def _aggregation_kind(feature: ExtractedFeature) -> str:
    units = feature.units.lower()
    name = feature.feature_name.lower()
    if "boolean" in units or name.endswith("_indicator") or name.endswith("_present"):
        return "indicator_max"
    if "density" in name:
        return "density_source_specific"
    if "count" in name or "count" in units:
        return "count_sum_capped"
    return "conflict_preserve_max"


def _aggregate_features(
    features: tuple[ExtractedFeature, ...],
) -> tuple[tuple[ExtractedFeature, ...], tuple[str, ...]]:
    grouped: dict[str, list[ExtractedFeature]] = defaultdict(list)
    for feature in features:
        grouped[feature.feature_name].append(feature)

    aggregated: list[ExtractedFeature] = []
    warnings: list[str] = []
    for feature_name, values in sorted(grouped.items()):
        if len(values) == 1:
            aggregated.append(values[0])
            continue

        kinds = {_aggregation_kind(value) for value in values}
        provenances = sorted({value.source_provenance for value in values})
        units = sorted({value.units for value in values})
        warnings.append(
            f"Duplicate feature '{feature_name}' observed from {', '.join(provenances)}; "
            f"aggregation rule(s): {', '.join(sorted(kinds))}."
        )
        if len(kinds) == 1 and "count_sum_capped" in kinds and len(units) == 1:
            combined_value = min(1.0, sum(value.value for value in values))
            rule = "Summed normalized count-like observations and capped at 1.0."
            units_out = units[0]
        elif kinds <= {"indicator_max"}:
            combined_value = max(value.value for value in values)
            rule = "Used max indicator value across sources."
            units_out = units[0] if len(units) == 1 else "mixed_indicator_units"
        elif kinds <= {"density_source_specific"} and len(units) == 1:
            combined_value = max(value.value for value in values)
            rule = (
                "Preserved source-specific density observations; scoring uses the max "
                "because compatible area denominators are not yet modeled."
            )
            units_out = units[0]
        else:
            combined_value = max(value.value for value in values)
            rule = (
                "Preserved conflicting source-specific observations; scoring uses the "
                "max bounded value and emits this warning."
            )
            units_out = units[0] if len(units) == 1 else "mixed_units"

        aggregated.append(
            ExtractedFeature(
                feature_name=feature_name,
                value=combined_value,
                units=units_out,
                source_provenance=",".join(provenances),
                coverage_notes=f"{rule} Source-specific observations remain in provenance.",
            )
        )
    return tuple(aggregated), tuple(warnings)


def _source_family_gap(family: str) -> DataGap:
    family_label = "GTFS/public_transit" if family == "public_transit" else family
    return DataGap(
        vector="public_sample",
        factor="source_coverage",
        gap=f"{family_label} source family is not present in the composed sample.",
        impact=(
            "Missing source family is treated as a data gap and source-coverage limit, "
            "not as zero exposure."
        ),
    )


def compose_public_sample(sample_path: Path) -> ComposedPublicSample:
    """Validate, load, and compose a governed public sample without network access."""
    layout_type = detect_sample_layout(sample_path)
    sample_manifest = _load_sample_manifest(sample_path, layout_type)
    sources = tuple(
        _load_composed_source(source_path)
        for source_path in _source_dirs(sample_path, layout_type)
    )
    extracted = tuple(
        feature
        for source in sources
        for feature in source.extracted_features
    )
    aggregated, warnings = _aggregate_features(extracted)
    source_families = tuple(
        sorted(
            {
                family
                for source in sources
                for family in source.detected_source_families
            }
        )
    )
    missing_families = tuple(
        family
        for family in SUPPORTED_SOURCE_FAMILIES
        if family not in source_families
    )
    data_gaps = tuple(
        [
            *(gap for source in sources for gap in source.data_gaps),
            *(_source_family_gap(family) for family in missing_families),
        ]
    )
    gtfs_summaries = tuple(
        summary
        for source in sources
        for summary in source.gtfs_summaries
    )
    city_open_data_summaries = tuple(
        summary
        for source in sources
        for summary in source.city_open_data_summaries
    )
    return ComposedPublicSample(
        sample_path=sample_path,
        layout_type=layout_type,
        sample_manifest=sample_manifest,
        sources=sources,
        extracted_features=extracted,
        aggregated_features=aggregated,
        data_gaps=data_gaps,
        aggregation_warnings=warnings,
        source_families_present=source_families,
        source_families_missing=missing_families,
        gtfs_summaries=gtfs_summaries,
        city_open_data_summaries=city_open_data_summaries,
    )


def inspect_public_sample(sample_path: Path) -> dict[str, Any]:
    """Return an auditable public-safe inspection report for a sample directory."""
    layout_type = detect_sample_layout(sample_path)
    sample_manifest = _load_sample_manifest(sample_path, layout_type)
    source_reports: list[dict[str, Any]] = []
    source_families: list[str] = []
    score_ready = True
    for source_path in _source_dirs(sample_path, layout_type):
        report = build_import_report(source_path)
        manifest_payload: dict[str, Any] | None = None
        source_family: str | None = None
        try:
            manifest = load_manifest(source_path / "source_manifest.yaml")
            manifest_payload = manifest_metadata(manifest)
            source_family = manifest.source_family
            source_families.append(source_family)
        except ManifestValidationError as exc:
            report = report if report.manifest_errors else build_import_report(source_path)
            source_reports.append(
                {
                    "source_path": source_path.as_posix(),
                    "source_manifest_found": (source_path / "source_manifest.yaml").exists(),
                    "source_manifest": None,
                    "source_family": None,
                    "import_report": report.as_dict(),
                    "manifest_error": str(exc),
                }
            )
            score_ready = False
            continue
        source_reports.append(
            {
                "source_path": source_path.as_posix(),
                "source_manifest_found": True,
                "source_manifest": manifest_payload,
                "source_family": source_family,
                "import_report": report.as_dict(),
                "manifest_error": None,
            }
        )
        score_ready = score_ready and report.manifest_valid

    unsupported = sorted(set(source_families) - set(SUPPORTED_SOURCE_FAMILIES))
    if unsupported:
        score_ready = False
    return {
        "sample_path": sample_path.as_posix(),
        "sample_layout_type": layout_type,
        "sample_manifest_found": (sample_path / "sample_manifest.yaml").exists(),
        "sample_manifest": sample_manifest,
        "source_families_detected": sorted(set(source_families)),
        "source_manifests_found": [
            report["source_path"]
            for report in source_reports
            if report["source_manifest_found"]
        ],
        "import_reports_by_source": source_reports,
        "undeclared_raw_files": {
            report["source_path"]: report["import_report"]["undeclared_raw_files"]
            for report in source_reports
        },
        "missing_raw_files": {
            report["source_path"]: report["import_report"]["missing_raw_files"]
            for report in source_reports
        },
        "license_public_repo_safety_status": {
            report["source_path"]: report["import_report"]["public_repo_safety"]
            for report in source_reports
        },
        "unsupported_source_families": unsupported,
        "score_ready": score_ready,
        "not_live_fetched": True,
    }


def composed_source_provenance(composed: ComposedPublicSample) -> dict[str, Any]:
    """Return provenance grouped by source family for composed outputs."""
    return {
        f"{source.manifest.source_family}:{source.manifest.source_id}": {
            "source_path": source.source_path.as_posix(),
            "source_manifest": manifest_metadata(source.manifest),
            "source_status": provenance_summary(source.manifest),
            "import_report": source.import_report.as_dict(),
            "raw_files": [
                path.relative_to(source.source_path).as_posix()
                for path in source.raw_files
            ],
            "not_live_fetched": True,
        }
        for source in composed.sources
    }
