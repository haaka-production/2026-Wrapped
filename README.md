# TechRap 2026

> *Your year. Your code. Your story.*

TechRap 2026 is an anonymous, public-data-only, MCP-powered annual developer Wrapped generator built with Next.js 15, FastAPI, FastMCP, MongoDB, Celery, Redis, and `uv`.

## Architecture

- **Frontend (`apps/web`)**: Next.js 15 App Router, React 19, strict TypeScript, Tailwind CSS, Framer Motion, Recharts.
- **Backend (`apps/api`)**: Python 3.12+, FastAPI, PyMongo Async, Celery + Redis, managed exclusively with `uv`.
- **MCP Server (`apps/api/src/techrap/mcp`)**: Centralized `FastMCP` server (Streamable HTTP transport) exposing public-data-only developer discovery and platform tools.
- **Database (`techrap`)**: MongoDB Atlas with anonymous sessions (`anonymous_sessions` TTL), public profile links, deduplicated `activity_events`, `metric_snapshots`, `yearly_analytics`, and `wrapped_sessions` with hashed random `share_token`s.

## Local Development

### 1. Start the TechRap MCP Server

```bash
cd apps/api
uv sync
uv run python -m techrap.mcp.server
```

### 2. Start the FastAPI Backend & Celery Worker

```bash
cd apps/api
uv run uvicorn techrap.main:app --reload
uv run celery -A techrap.workers.celery_app worker --loglevel=info
```

### 3. Start the Frontend (`apps/web`)

```bash
cd apps/web
npm install
npm run dev
```

## Verification

```bash
# Backend
cd apps/api
uv run ruff check .
uv run mypy src
uv run pytest -v

# Frontend
cd apps/web
npm run type-check
npm run lint
npm run build
```
