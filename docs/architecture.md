# TechRap 2026 Architecture

## Overview

TechRap 2026 is an **anonymous, public-data-only, MCP-powered** annual developer Wrapped generator.

```text
Next.js Frontend (apps/web)
  |
  v
FastAPI Gateway (apps/api)  <--->  Anonymous Sessions (MongoDB TTL)
  |
  v
TechRap MCP Client
  |  (Streamable HTTP)
  v
Centralized TechRap FastMCP Server (techrap.mcp.server)
  |
  v
Public Platform Adapters  <--->  Redis Cache (1h TTL)
  |
  v
Normalized Events & Analytics (MongoDB) ---> Wrapped Story + Random Share Tokens
```

## Key Architectural Guarantees

- **No user registration or OAuth**: Visitors start immediately with an HTTP-only anonymous session (`anonymous_sessions`).
- **Public data only**: Only approved public platform APIs and public profile links are queried; private-credential integrations (`vercel`, `render`, `gitlab`) are excluded.
- **MCP separation**: FastAPI never invokes platform scrapers directly; all public profile discovery and activity retrieval go through `TechRapMCPClient` -> `FastMCP`.
- **Random share tokens**: Public sharing uses `POST /api/v1/wrapped/{year}/share` to issue a non-guessable `share_token` (stored hashed in MongoDB) served at `/share/[token]`.
