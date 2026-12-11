# TechRap 2026 — Test Harness Guide

The TechRap 2026 Test Harness lets you run and verify the entire anonymous, MCP-powered product end-to-end **without** needing MongoDB Atlas, Docker, or Redis.

## 1. Automated End-to-End Harness (`pytest`)

Runs the full anonymous user journey (`POST /sessions/anonymous` -> `GET /platforms` -> `POST /profiles` -> `POST /sync` via MCP -> `GET /analytics/2026` -> `POST /wrapped/2026/generate` -> `POST /wrapped/2026/share` -> `GET /public/{share_token}` -> `DELETE /wrapped/2026/share` -> `DELETE /sessions/current`):

```bash
cd apps/api
uv run --no-sync pytest tests/test_e2e_harness.py -v
```

## 2. Interactive Full-Stack Harness (API + Next.js UI)

```powershell
.\infrastructure\scripts\start-harness.ps1
```

Open `http://localhost:3000` (or `http://localhost:3000/generate`) to walk through discovery, MCP sync, dashboard analytics, Wrapped slides, and share-token publishing.
