# TechRap 2026 — API Reference (`/api/v1`)

All session-scoped mutating endpoints (`POST`, `PATCH`, `DELETE`) require the HTTP-only `techrap_anon_session` cookie and a matching `X-CSRF-Token` header for `techrap_csrf`.

## Health
- `GET /api/v1/health` — Liveness probe
- `GET /api/v1/health/ready` — Readiness probe (MongoDB + Redis)

## Anonymous Sessions
- `POST /api/v1/sessions/anonymous` — Create or resume an anonymous session (no PII)
- `GET /api/v1/sessions/current` — Inspect current anonymous session metadata
- `DELETE /api/v1/sessions/current` — Revoke current anonymous session and clear cookies

## Platforms & Public Discovery
- `GET /api/v1/platforms` — List supported public-data platforms and capabilities
- `POST /api/v1/discovery` — Discover linked public profiles via TechRap MCP
- `GET /api/v1/profiles` — List public profiles linked to the current session
- `POST /api/v1/profiles` — Link a public profile by username or URL (SSRF-validated)
- `DELETE /api/v1/profiles/{profile_id}` — Remove a linked profile and its cached session data

## Sync, Analytics & Imports
- `POST /api/v1/sync` — Sync all linked profiles in the current session via MCP
- `POST /api/v1/sync/{connection_id}` — Sync a single linked profile via MCP
- `GET /api/v1/sync/{job_id}` — Inspect sync job status
- `GET /api/v1/analytics/{year}` — Aggregated annual analytics with coverage & provenance
- `GET /api/v1/analytics/{year}/monthly` — 12-month activity breakdown
- `POST /api/v1/imports` — Upload manual data (marked `is_user_provided=true`)

## Wrapped & Public Sharing
- `POST /api/v1/wrapped/{year}/generate` — Generate Wrapped story (private by default)
- `GET /api/v1/wrapped/{year}` — Fetch session's Wrapped story
- `POST /api/v1/wrapped/{year}/share` — Publish recap and generate a random `share_token`
- `DELETE /api/v1/wrapped/{year}/share` — Revoke public share token
- `GET /api/v1/public/{share_token}` — Public Wrapped recap (no session required)
