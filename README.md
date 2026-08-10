# AI Performance Engineer

AI-assisted code performance analysis: paste code, get LLM-identified bottlenecks and
concrete optimization recommendations, via a small LangGraph pipeline behind a FastAPI
backend and a Next.js frontend.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the module layout and request flow.

## Prerequisites

- Python 3.11+
- Node.js 20+
- An Anthropic API key
- For Lighthouse audits (`POST /api/v1/lighthouse`): a local Google Chrome (or other
  Chromium-based browser) installation, discoverable by `chrome-launcher`

## Setup

```bash
cp .env.example .env
# then set ANTHROPIC_API_KEY in .env
```

### Backend

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

uvicorn backend.app.main:app --reload
# API on http://localhost:8000, docs at /docs
```

### Frontend

```bash
cd frontend
cp .env.local.example .env.local
npm install
npm run dev
# UI on http://localhost:3000
```

### Lighthouse audits

The Lighthouse runner is a separate Node.js project (`services/lighthouse/`), decoupled
from the frontend build:

```bash
cd services/lighthouse
npm install
```

Try the runner script standalone first, without the backend:

```bash
node services/lighthouse/run-lighthouse.mjs https://example.com
```

Once the backend is running (see above):

```bash
curl -X POST http://127.0.0.1:8000/api/v1/lighthouse \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### AI analysis of a Lighthouse report

`POST /api/v1/lighthouse/analyze` takes a Lighthouse report — the same JSON shape returned
above (`url`, `scores`, `audits`; extra fields like `id`/`report_path` are ignored) — and
returns prioritized, severity-ranked recommendations with estimated score impact. Requires
`ANTHROPIC_API_KEY` to be set, same as `/api/v1/analysis`.

Pipe the previous response straight in:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/lighthouse \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}' \
| curl -X POST http://127.0.0.1:8000/api/v1/lighthouse/analyze \
  -H "Content-Type: application/json" \
  -d @-
```

Each issue in the response looks like:

```json
{
  "title": "Render-blocking resources",
  "category": "Performance",
  "severity": "high",
  "estimated_improvement": "+15 points to Performance if fixed",
  "recommendation": "Defer non-critical CSS/JS so first paint isn't blocked on it."
}
```

### Tests

```bash
pytest
```

This runs the fast/offline suite only. Tests marked `integration` (currently just the
live Lighthouse-against-example.com test) are excluded by default via `pytest.ini` since
they launch a real headless browser and hit the network:

```bash
pytest -m integration tests/test_lighthouse_live.py -v
```

## Docker

```bash
docker compose -f docker/docker-compose.yml up --build
```

Runs backend on `:8000` and frontend on `:3000`. Analysis reports are written to
`./reports` on the host via a bind mount.
