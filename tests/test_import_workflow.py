from pathlib import Path
from shutil import copytree

import pytest
import yaml
from typer.testing import CliRunner

from uts_signature.cli import app
from uts_signature.sources.checksums import compute_sha256
from uts_signature.sources.import_workflow import (
    build_import_report,
    prepare_sample_directory,
)
from uts_signature.sources.manifest import ManifestValidationError, load_manifest
from uts_signature.sources.public_sample_loader import load_public_sample

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_PATH = ROOT / "data/public_samples/osm_overture_example"
MANIFEST_PATH = SAMPLE_PATH / "source_manifest.yaml"


def _copy_sample(tmp_path: Path) -> Path:
    sample = tmp_path / "sample"
    copytree(SAMPLE_PATH, sample)
    return sample


def _write_manifest(path: Path, payload: dict[str, object]) -> None:
    path.write_text(yaml.safe_dump(payload, sort_keys=False))


def _manifest_payload() -> dict[str, object]:
    return yaml.safe_load(MANIFEST_PATH.read_text())


def test_checksum_computation_works() -> None:
    raw_file = SAMPLE_PATH / "raw/sample_osm_pois.geojson"

    assert compute_sha256(raw_file) == (
        "9d7db4897c56fdfad213477b80f41d69617977a964739f4c9c8e30537503a08a"
    )


def test_import_report_detects_declared_raw_files() -> None:
    report = build_import_report(SAMPLE_PATH)

    assert report.manifest_valid is True
    assert report.declared_raw_files == ("raw/sample_osm_pois.geojson",)
    assert report.present_declared_raw_files == ("raw/sample_osm_pois.geojson",)
    assert not report.undeclared_raw_files
    assert not report.checksum_errors


def test_import_report_detects_undeclared_raw_files(tmp_path: Path) -> None:
    sample = _copy_sample(tmp_path)
    (sample / "raw/extra.geojson").write_text('{"type": "FeatureCollection", "features": []}')

    report = build_import_report(sample)

    assert report.manifest_valid is False
    assert report.undeclared_raw_files == ("raw/extra.geojson",)
    assert "not declared" in " ".join(report.manifest_errors)


def test_manifest_validation_fails_when_attribution_text_missing(tmp_path: Path) -> None:
    payload = _manifest_payload()
    payload["attribution_required"] = True
    payload["attribution_text"] = ""
    path = tmp_path / "source_manifest.yaml"
    _write_manifest(path, payload)

    with pytest.raises(ManifestValidationError, match="attribution_text"):
        load_manifest(path)


def test_manifest_validation_fails_when_public_repo_license_unknown(
    tmp_path: Path,
) -> None:
    payload = _manifest_payload()
    payload["include_in_public_repo"] = True
    payload["license_or_terms_status"] = "unknown"
    path = tmp_path / "source_manifest.yaml"
    _write_manifest(path, payload)

    with pytest.raises(ManifestValidationError, match="license_or_terms_status"):
        load_manifest(path)


def test_manifest_validation_fails_on_checksum_mismatch(tmp_path: Path) -> None:
    sample = _copy_sample(tmp_path)
    payload = yaml.safe_load((sample / "source_manifest.yaml").read_text())
    payload["raw_file_checksums"] = {"raw/sample_osm_pois.geojson": "0" * 64}
    _write_manifest(sample / "source_manifest.yaml", payload)

    with pytest.raises(ManifestValidationError, match="checksum mismatch"):
        load_public_sample(sample)


def test_init_sample_creates_expected_directory_structure(tmp_path: Path) -> None:
    sample = prepare_sample_directory("my_public_city_sample", base_path=tmp_path)

    assert (sample / "README.md").exists()
    assert (sample / "source_manifest.yaml").exists()
    assert (sample / "raw/.gitkeep").exists()
    assert (sample / "processed/.gitkeep").exists()


def test_import_report_cli_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["sources", "import-report", "--sample-path", str(SAMPLE_PATH)],
    )

    assert result.exit_code == 0
    assert "raw/sample_osm_pois.geojson" in result.stdout
    assert "not_live_fetched" in result.stdout


def test_checksum_cli_works() -> None:
    runner = CliRunner()

    result = runner.invoke(
        app,
        ["sources", "checksum", "--sample-path", str(SAMPLE_PATH)],
    )

    assert result.exit_code == 0
    assert "9d7db4897c56fdfad213477b80f41d69617977a964739f4c9c8e30537503a08a" in result.stdout
