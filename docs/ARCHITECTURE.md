# Architecture

## Layout

- `backend/` — FastAPI app (clean architecture: `api` → `services` → `schemas`, config/logging in `core`). Owns HTTP concerns only.
- `agents/` — LangGraph orchestration. A `StateGraph` over `PerformanceAnalysisState` with two nodes: `profiler` (finds bottlenecks) then `optimizer` (proposes fixes). No FastAPI dependency, so it can be driven by a CLI, worker, or test without the web layer.
- `services/` — Shared, framework-agnostic building blocks used by `agents` (and importable by `backend`): LLM client factory (`llm.py`), prompt templates (`prompts.py`), their own settings (`config.py`), the SSRF guard shared by every URL-accepting feature (`url_safety.py`), the source-by-URL fetcher (used via `backend/app/services/source_fetcher.py`), and the Lighthouse audit bridge (`lighthouse_runner.py` + the Node.js runner in `lighthouse/`).
- `frontend/` — Next.js App Router UI that posts to the backend's `/api/v1/analysis` endpoint and renders bottlenecks/recommendations.
- `docker/` — `backend.Dockerfile`, `frontend.Dockerfile`, and `docker-compose.yml`. Build context for both Dockerfiles is the repo root, since the backend image needs `backend/`, `agents/`, and `services/` together.
- `reports/` — Output directory. Each analysis run is persisted as `<analysis_id>.json`, and each Lighthouse audit as `lighthouse-<id>.json`, by their respective backend services.

## Request flow

1. Frontend `POST /api/v1/analysis` with `{ code, language, goal }`.
2. `backend/app/api/v1/endpoints/analysis.py` validates the request (`AnalysisRequest`) and calls `analysis_service.run_analysis`.
3. `analysis_service` invokes the compiled LangGraph graph from `agents/graph.py`.
4. `profiler` and `optimizer` nodes each call the shared LLM client (`services/llm.py`) with a dedicated system prompt (`services/prompts.py`).
5. The result is written to `reports/<id>.json` and returned as `AnalysisResponse`.

## Lighthouse audits

`POST /api/v1/lighthouse` scores a public URL for Performance, Accessibility, SEO, and
Best Practices:

1. `backend/app/api/v1/endpoints/lighthouse.py` validates the request (`LighthouseRequest`)
   and calls `lighthouse_service.run_lighthouse`.
2. `lighthouse_service` calls `services/lighthouse_runner.run_lighthouse_audit`, which first
   runs the URL through the shared `services/url_safety.ensure_safe_http_url` SSRF guard,
   then shells out to `node services/lighthouse/run-lighthouse.mjs <url>`.
3. The Node script launches headless Chrome via `chrome-launcher` and runs the `lighthouse`
   npm package (there is no Python equivalent), printing `{ url, fetchTime, scores }` as
   JSON on stdout.
4. `lighthouse_runner.py` parses that JSON, maps failures (missing Node.js, timeout,
   non-zero exit, malformed output) to `LighthouseError`, and returns the payload.
5. `lighthouse_service` maps the raw scores onto `LighthouseScores`, persists the full
   result to `reports/lighthouse-<id>.json`, and returns `LighthouseResponse`.

This is the one part of the stack with a hard Node.js runtime dependency beyond the
frontend build — `services/lighthouse/` has its own `package.json` (`lighthouse` +
`chrome-launcher`), installed separately from `frontend/`, and requires a local
Chrome/Chromium installation to actually run.

## Why two separate settings objects

`backend/app/core/config.py` (`BACKEND_*` env vars) and `services/config.py` (`ANTHROPIC_*` env vars) are intentionally separate `BaseSettings` classes rather than one shared settings module. `agents`/`services` have no import dependency on `backend`, so they stay usable from a non-HTTP context (CLI, worker, test) without pulling in FastAPI.
