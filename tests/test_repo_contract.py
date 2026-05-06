import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_project_memory_files_exist() -> None:
    assert (ROOT / "CODEX.md").exists()
    assert (ROOT / "AGENTS.md").exists()
    assert (ROOT / "docs/status/phase_registry.yaml").exists()


def test_phase_13_route_exposure_scoring_is_complete() -> None:
    registry = yaml.safe_load((ROOT / "docs/status/phase_registry.yaml").read_text())

    assert registry["phases"]["phase_00_repo_operating_system"]["status"] == "complete"
    assert registry["phases"]["phase_01_city_baseline_signature"]["status"] == "complete"
    assert registry["phases"]["phase_02_public_source_city_ingestion"]["status"] == "complete"
    assert registry["phases"]["phase_03_file_backed_osm_overture_adapter"]["status"] == "complete"
    assert registry["phases"]["phase_04_real_public_source_import_workflow"]["status"] == "complete"
    phase_05 = registry["phases"]["phase_05_first_real_public_geospatial_sample"]
    assert phase_05["status"] == "complete"
    phase_06 = registry["phases"]["phase_06_coverage_aware_scoring"]
    assert phase_06["status"] == "complete"
    phase_07 = registry["phases"]["phase_07_gtfs_source_family_adapter"]
    assert phase_07["status"] == "complete"
    phase_08 = registry["phases"]["phase_08_multi_source_public_sample_composition"]
    assert phase_08["status"] == "complete"
    phase_09 = registry["phases"]["phase_09_city_open_data_adapter"]
    assert phase_09["status"] == "complete"
    phase_10 = registry["phases"]["phase_10_h3_geospatial_indexing"]
    assert phase_10["status"] == "complete"
    phase_11 = registry["phases"]["phase_11_point_radius_signature"]
    assert phase_11["status"] == "complete"
    phase_12 = registry["phases"]["phase_12_h3_cell_level_scoring"]
    assert phase_12["status"] == "complete"
    phase_13 = registry["phases"]["phase_13_route_exposure_scoring"]
    assert phase_13["status"] == "complete"


def test_repo_skills_have_codex_frontmatter() -> None:
    skill_files = sorted((ROOT / ".agents/skills").glob("*/SKILL.md"))

    assert skill_files
    for skill_file in skill_files:
        text = skill_file.read_text()
        assert text.startswith("---\n"), f"{skill_file} missing opening frontmatter"
        _, frontmatter, _ = text.split("---", 2)
        metadata = yaml.safe_load(frontmatter)

        assert metadata["name"].strip(), f"{skill_file} missing skill name"
        assert metadata["description"].strip(), f"{skill_file} missing skill description"


def test_codex_hooks_json_matches_loader_contract() -> None:
    hooks_config = json.loads((ROOT / ".codex/hooks.json").read_text())

    assert isinstance(hooks_config["hooks"], dict)
    for event_hooks in hooks_config["hooks"].values():
        assert isinstance(event_hooks, list)
        for hook_group in event_hooks:
            assert isinstance(hook_group["hooks"], list)
            for handler in hook_group["hooks"]:
                assert handler["type"]
                assert handler["command"]


def test_docs_do_not_present_test_fixtures_as_representative_examples() -> None:
    docs_to_check = [
        ROOT / "README.md",
        ROOT / "docs/concept/uts_signature_model.md",
        ROOT / "docs/concept/vanguard_factor_model.md",
        ROOT / "docs/concept/model_assumptions.md",
        ROOT / "docs/governance/data_source_policy.md",
        ROOT / "docs/governance/data_limitations.md",
        ROOT / "docs/status/current_context.md",
        ROOT / "docs/status/backlog.md",
    ]
    forbidden = [
        "baseline_metro",
        "transit_hub_city",
        "commercial_border_city",
        "synthetic city profiles",
        "synthetic examples",
    ]

    for doc_path in docs_to_check:
        text = doc_path.read_text()
        for phrase in forbidden:
            assert phrase not in text, f"{phrase} found in {doc_path}"
