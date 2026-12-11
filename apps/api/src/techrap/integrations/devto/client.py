"""Async HTTP client for Dev.to (Forem) public API."""

from typing import Any

import httpx

DEVTO_API_BASE = "https://dev.to/api"


class DevToClientError(Exception):
    """Raised when Dev.to API fails."""


class DevToClient:
    """Client for Dev.to public user and article endpoints."""

    async def get_articles(self, username: str) -> list[dict[str, Any]]:
        """Fetch published articles for a Dev.to username."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{DEVTO_API_BASE}/articles",
                params={"username": username, "per_page": 100},
            )
        if resp.status_code >= 400:
            raise DevToClientError(f"Dev.to API error: {resp.status_code}")
        return [dict(a) for a in (resp.json() or [])]
