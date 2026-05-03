from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_project_memory_files_exist() -> None:
    assert (ROOT / "CODEX.md").exists()
    assert (ROOT / "AGENTS.md").exists()
    assert (ROOT / "docs/status/phase_registry.yaml").exists()


def test_active_phase_is_phase_00_repo_operating_system() -> None:
    registry = yaml.safe_load((ROOT / "docs/status/phase_registry.yaml").read_text())

    assert registry["phases"]["phase_00_repo_operating_system"]["status"] == "active"
