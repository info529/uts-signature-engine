# UTS Signature Engine

UTS Signature Engine is a public, defensive, analytic project for estimating a location-specific Ubiquitous Technical Surveillance exposure signature from public geospatial indicators, public infrastructure indicators, and synthetic or sample data.

The repository is public from the start. Every file, fixture, example, comment, and issue must be safe for public release. The project is for defensive exposure assessment, OPSEC awareness, analytic sensemaking, public-data research, educational modeling, and uncertainty-aware risk visualization. It must not provide exploit guidance, surveillance evasion guidance, collection tasking, bypass instructions, credential theft support, stalking support, individual targeting, personal-data ingestion in the MVP, or use of stolen, leaked, classified, proprietary, protected, or scraped protected data.

## UTS Signature

The eventual model will estimate six exposure vectors:

1. `visual_physical`
2. `electronic_signals`
3. `cyber_financial`
4. `travel`
5. `online_activity_services`
6. `radr_fusion`

## VANGUARD Factor Model

VANGUARD is the factor schema used to score and explain each vector:

1. Visibility
2. Activity Pattern
3. Networks / Infrastructure
4. Geospatial Context
5. User / Identity Data
6. Architecture / Fusion Maturity
7. Retention / Resolution
8. Devices / Artifacts

UTS vectors are exposure domains and final score outputs. VANGUARD factors are scoring and explanation dimensions applied across each vector. The initial implementation supports a vector-by-factor scoring matrix using placeholder synthetic scoring.

## Phase Plan

- Phase 00: repo operating system, safety boundaries, hooks, docs, skills, tests
- Phase 01: weighted city baseline signature
- Phase 02: point-radius signature
- Phase 03: H3 map layer
- Phase 04: knowledge graph explanations
- Phase 05: Bayesian / factor graph uncertainty
- Phase 06: UI dashboard

Current status: `phase_00_repo_operating_system` is active.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
uts-signature score --location "Washington, DC" --radius-m 1000
```

Heavy geospatial dependencies such as `geopandas`, `shapely`, `pyarrow`, and `h3` are included because the project is geospatial by design. Phase 00 does not perform live geocoding, live map calls, or live data fetching.

## Codex-Only Workflow

`AGENTS.md` is the main Codex project instruction file. This repository is designed for Codex CLI and Codex app workflows only. Do not add Claude-specific files, agent configs, commands, or references.

Before meaningful work, Codex should read the project memory and governance files listed in `AGENTS.md`. Every meaningful task must append an entry to `CODEX.md`.

## Limitations

The current code is a placeholder scaffold. It uses synthetic/sample data only and does not implement live APIs, full model logic, map UI, probabilistic modeling, factor graphs, or personal data ingestion.
