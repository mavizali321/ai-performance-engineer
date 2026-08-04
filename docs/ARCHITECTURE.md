# Architecture

## Layout

- `backend/` — FastAPI app (clean architecture: `api` → `services` → `schemas`, config/logging in `core`). Owns HTTP concerns only.
- `agents/` — LangGraph orchestration. A `StateGraph` over `PerformanceAnalysisState` with two nodes: `profiler` (finds bottlenecks) then `optimizer` (proposes fixes). No FastAPI dependency, so it can be driven by a CLI, worker, or test without the web layer.
- `services/` — Shared, framework-agnostic building blocks used by `agents` (and importable by `backend`): LLM client factory (`llm.py`), prompt templates (`prompts.py`), and their own settings (`config.py`).
- `frontend/` — Next.js App Router UI that posts to the backend's `/api/v1/analysis` endpoint and renders bottlenecks/recommendations.
- `docker/` — `backend.Dockerfile`, `frontend.Dockerfile`, and `docker-compose.yml`. Build context for both Dockerfiles is the repo root, since the backend image needs `backend/`, `agents/`, and `services/` together.
- `reports/` — Output directory. Each analysis run is persisted as `<analysis_id>.json` here by `backend/app/services/analysis_service.py`.

## Request flow

1. Frontend `POST /api/v1/analysis` with `{ code, language, goal }`.
2. `backend/app/api/v1/endpoints/analysis.py` validates the request (`AnalysisRequest`) and calls `analysis_service.run_analysis`.
3. `analysis_service` invokes the compiled LangGraph graph from `agents/graph.py`.
4. `profiler` and `optimizer` nodes each call the shared LLM client (`services/llm.py`) with a dedicated system prompt (`services/prompts.py`).
5. The result is written to `reports/<id>.json` and returned as `AnalysisResponse`.

## Why two separate settings objects

`backend/app/core/config.py` (`BACKEND_*` env vars) and `services/config.py` (`ANTHROPIC_*` env vars) are intentionally separate `BaseSettings` classes rather than one shared settings module. `agents`/`services` have no import dependency on `backend`, so they stay usable from a non-HTTP context (CLI, worker, test) without pulling in FastAPI.
