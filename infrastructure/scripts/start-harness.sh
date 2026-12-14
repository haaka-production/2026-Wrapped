#!/usr/bin/env bash
# Launches TechRap 2026 in local test-harness mode (no MongoDB/Redis/Docker required).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"

(cd "$ROOT/apps/api" && uv run --no-sync python -m techrap.harness.server) &
API_PID=$!
trap 'kill $API_PID 2>/dev/null || true' EXIT

cd "$ROOT/apps/web"
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 npm run dev
