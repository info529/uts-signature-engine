# Codex Subagent Roles

These files are instruction documents for future Codex prompts. They are not external agent configs.

When work is parallelizable, future Codex prompts should explicitly spawn the relevant subagents and assign disjoint responsibilities. Each subagent must read the required project context from `AGENTS.md`, follow public-repo constraints, and ensure meaningful work is reflected in `CODEX.md`.

Available roles:

- orchestrator
- geo_data_engineer
- model_engineer
- graph_engineer
- ui_engineer
- qa_reviewer
- safety_reviewer
- docs_ledger
