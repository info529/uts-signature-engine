from pathlib import Path

import yaml

from uts_signature.vanguard import VANGUARD_FACTORS
from uts_signature.vectors import UTS_VECTORS

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "configs/public_source_catalog.yaml"

REQUIRED_FIELDS = {
    "source_id",
    "source_name",
    "source_family",
    "public_url",
    "source_type",
    "requires_api_key",
    "license_or_terms_status",
    "public_repo_safe",
    "personal_data_risk",
    "geographic_granularity",
    "update_cadence",
    "likely_uts_vectors_supported",
    "likely_vanguard_factors_supported",
    "candidate_features",
    "limitations",
    "phase_recommendation",
}


def _catalog() -> dict[str, object]:
    return yaml.safe_load(CATALOG_PATH.read_text())


def test_public_source_catalog_yaml_parses() -> None:
    catalog = _catalog()

    assert catalog["status"] == "planning_catalog_only"
    assert catalog["defaults"]["live_fetching_enabled"] is False
    assert catalog["sources"]


def test_each_source_has_required_fields() -> None:
    for source in _catalog()["sources"]:
        assert REQUIRED_FIELDS <= set(source), source["source_id"]


def test_catalog_sources_map_only_to_valid_vectors_and_factors() -> None:
    valid_vectors = set(UTS_VECTORS)
    valid_factors = set(VANGUARD_FACTORS)

    for source in _catalog()["sources"]:
        assert set(source["likely_uts_vectors_supported"]) <= valid_vectors
        assert set(source["likely_vanguard_factors_supported"]) <= valid_factors


def test_rejected_sources_are_not_phase_02_candidates() -> None:
    for source in _catalog()["sources"]:
        if source["phase_recommendation"] == "reject_for_uts":
            assert source["source_id"] in {"polymarket", "kalshi", "dune"}
        if source["source_id"] in {"polymarket", "kalshi", "dune"}:
            assert source["phase_recommendation"] == "reject_for_uts"


def test_sources_requiring_api_keys_are_not_mandatory_defaults() -> None:
    catalog = _catalog()
    mandatory_sources = set(catalog["defaults"]["mandatory_sources"])

    for source in catalog["sources"]:
        if source["requires_api_key"] is True:
            assert source["default_enabled"] is False
            assert source["source_id"] not in mandatory_sources


def test_gtfs_catalog_entry_is_file_backed_public_transit() -> None:
    gtfs = next(
        source
        for source in _catalog()["sources"]
        if source["source_id"] == "gtfs_public_transit_feeds"
    )

    assert gtfs["source_family"] == "public_transit"
    assert gtfs["source_type"] == "public_static_feed"
    assert gtfs["requires_api_key"] is False
    assert gtfs["license_or_terms_status"] == "requires_review"
    assert gtfs["public_repo_safe"] == "requires_review"
    assert gtfs["personal_data_risk"] == "low"
    assert {"travel", "visual_physical", "radr_fusion"} <= set(
        gtfs["likely_uts_vectors_supported"]
    )


def test_city_open_data_catalog_entry_is_file_backed_municipal_dataset() -> None:
    city_open_data = next(
        source
        for source in _catalog()["sources"]
        if source["source_id"] == "city_open_data_portals"
    )

    assert city_open_data["source_family"] == "city_open_data"
    assert city_open_data["source_type"] == "public_municipal_dataset"
    assert city_open_data["license_or_terms_status"] == "requires_review"
    assert city_open_data["public_repo_safe"] == "requires_review"
    assert city_open_data["personal_data_risk"] == "medium"
    assert {
        "visual_physical",
        "electronic_signals",
        "travel",
        "online_activity_services",
        "radr_fusion",
    } <= set(city_open_data["likely_uts_vectors_supported"])
    assert {
        "visibility",
        "networks_infrastructure",
        "geospatial_context",
        "activity_pattern",
        "retention_resolution",
        "architecture_fusion_maturity",
    } <= set(city_open_data["likely_vanguard_factors_supported"])
