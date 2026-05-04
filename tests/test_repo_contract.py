import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_project_memory_files_exist() -> None:
    assert (ROOT / "CODEX.md").exists()
    assert (ROOT / "AGENTS.md").exists()
    assert (ROOT / "docs/status/phase_registry.yaml").exists()


def test_active_phase_is_phase_01_city_baseline_signature() -> None:
    registry = yaml.safe_load((ROOT / "docs/status/phase_registry.yaml").read_text())

    assert registry["phases"]["phase_00_repo_operating_system"]["status"] == "complete"
    assert registry["phases"]["phase_01_city_baseline_signature"]["status"] == "active"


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
