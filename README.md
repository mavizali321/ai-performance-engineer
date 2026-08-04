# AI Performance Engineer

AI-assisted code performance analysis: paste code, get LLM-identified bottlenecks and
concrete optimization recommendations, via a small LangGraph pipeline behind a FastAPI
backend and a Next.js frontend.

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the module layout and request flow.

## Prerequisites

- Python 3.11+
- Node.js 20+
- An Anthropic API key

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

### Tests

```bash
pytest
```

## Docker

```bash
docker compose -f docker/docker-compose.yml up --build
```

Runs backend on `:8000` and frontend on `:3000`. Analysis reports are written to
`./reports` on the host via a bind mount.
