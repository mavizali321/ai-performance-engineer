# Architecture

## Layout

- `backend/` — FastAPI app (clean architecture: `api` → `services` → `schemas`, config/logging in `core`). Owns HTTP concerns only.
- `agents/` — LangGraph orchestration, no FastAPI dependency so it can be driven by a CLI, worker, or test without the web layer. Two separate graphs:
  - `graph.py` — `StateGraph` over `PerformanceAnalysisState` with two nodes: `profiler` (finds bottlenecks) then `optimizer` (proposes fixes).
  - `lighthouse_graph.py` — `StateGraph` over `LighthouseAnalysisState` with one node, `lighthouse_analyzer`, that turns a Lighthouse report into prioritized, severity-ranked issues.
- `services/` — Shared, framework-agnostic building blocks used by `agents` (and importable by `backend`): LLM client factory (`llm.py`), prompt templates (`prompts.py`), their own settings (`config.py`), the SSRF guard shared by every URL-accepting feature (`url_safety.py`), the source-by-URL fetcher (used via `backend/app/services/source_fetcher.py`), and the Lighthouse audit bridge (`lighthouse_runner.py` + the Node.js runner in `lighthouse/`).
- `frontend/` — Next.js App Router UI that posts to the backend's `/api/v1/analysis` endpoint and renders bottlenecks/recommendations.
- `docker/` — `backend.Dockerfile`, `frontend.Dockerfile`, and `docker-compose.yml`. Build context for both Dockerfiles is the repo root, since the backend image needs `backend/`, `agents/`, and `services/` together.
- `reports/` — Output directory. Each code analysis run is persisted as `<analysis_id>.json`, each Lighthouse audit as `lighthouse-<id>.json`, and each Lighthouse AI analysis as `lighthouse-analysis-<id>.json`, by their respective backend services.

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
   npm package (there is no Python equivalent), printing `{ url, fetchTime, scores, audits }`
   as JSON on stdout. `audits` is the worst-scoring failing audits (score < 0.9) across all
   four categories — title, description, score, and a human-readable `displayValue` (e.g.
   "Potential savings of 340 ms") — capped at 15, so there's concrete detail beyond the four
   category scores for the analysis step below to reason about.
4. `lighthouse_runner.py` parses that JSON, maps failures (missing Node.js, timeout,
   non-zero exit, malformed output) to `LighthouseError`, and returns the payload.
5. `lighthouse_service` maps the raw scores onto `LighthouseScores` and the raw audits onto
   `LighthouseAudit`, persists the full result to `reports/lighthouse-<id>.json`, and returns
   `LighthouseResponse`.

This is the one part of the stack with a hard Node.js runtime dependency beyond the
frontend build — `services/lighthouse/` has its own `package.json` (`lighthouse` +
`chrome-launcher`), installed separately from `frontend/`, and requires a local
Chrome/Chromium installation to actually run.

## Lighthouse AI analysis

`POST /api/v1/lighthouse/analyze` takes a Lighthouse report (the same shape returned by
`POST /api/v1/lighthouse` — extra fields like `id`/`report_path` are ignored, so the prior
response can be posted here unchanged) and returns prioritized, severity-ranked
recommendations with estimated score impact:

1. `backend/app/api/v1/endpoints/lighthouse.py` validates the request
   (`LighthouseAnalysisRequest`: `url`, `scores`, `audits`) and calls
   `lighthouse_analysis_service.run_lighthouse_analysis`.
2. `lighthouse_analysis_service` invokes the compiled LangGraph graph from
   `agents/lighthouse_graph.py`.
3. Its single node, `lighthouse_analyzer` (`agents/nodes/lighthouse_analyzer.py`), calls the
   shared LLM client (`services/llm.py`) with a dedicated system prompt
   (`LIGHTHOUSE_ANALYZER_SYSTEM_PROMPT` in `services/prompts.py`) that asks for a JSON array
   of issues, each with `title`, `category`, `severity` (`high`/`medium`/`low`),
   `estimated_improvement` (e.g. `"+15 points to Performance if fixed"`), and
   `recommendation`. The node parses and validates that JSON (tolerating a stray ```` ```json
   ```` fence), raising `LighthouseAnalysisError` if the model didn't return a JSON array.
4. `lighthouse_analysis_service` validates each issue against `LighthouseIssue`, persists the
   result to `reports/lighthouse-analysis-<id>.json`, and returns `LighthouseAnalysisResponse`.

Kept as a separate graph/node/service from the code-analysis pipeline (rather than reusing
`profiler`/`optimizer`) since the input/output shape is unrelated to code bottleneck analysis.

## Why two separate settings objects

`backend/app/core/config.py` (`BACKEND_*` env vars) and `services/config.py` (`ANTHROPIC_*` env vars) are intentionally separate `BaseSettings` classes rather than one shared settings module. `agents`/`services` have no import dependency on `backend`, so they stay usable from a non-HTTP context (CLI, worker, test) without pulling in FastAPI.
