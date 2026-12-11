"""Async HTTP client for the official Codeforces Public API."""

from typing import Any

import httpx

CODEFORCES_API_BASE = "https://codeforces.com/api"


class CodeforcesClientError(Exception):
    """Raised when Codeforces API returns an error."""


class CodeforcesClient:
    """Client for Codeforces public endpoints."""

    async def _get(self, method: str, params: dict[str, Any]) -> Any:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(f"{CODEFORCES_API_BASE}/{method}", params=params)
        if resp.status_code >= 400:
            raise CodeforcesClientError(f"Codeforces HTTP error: {resp.status_code}")
        data = resp.json()
        if data.get("status") != "OK":
            raise CodeforcesClientError(
                str(data.get("comment") or "Codeforces API failed.")
            )
        return data.get("result")

    async def get_user_info(self, handle: str) -> dict[str, Any]:
        """Fetch user info by Codeforces handle."""
        result = await self._get("user.info", {"handles": handle})
        if not result:
            raise CodeforcesClientError(f"Codeforces user '{handle}' not found.")
        return dict(result[0])

    async def get_user_rating(self, handle: str) -> list[dict[str, Any]]:
        """Fetch rating change history."""
        result = await self._get("user.rating", {"handle": handle})
        return [dict(item) for item in (result or [])]

    async def get_user_status(
        self, handle: str, count: int = 500
    ) -> list[dict[str, Any]]:
        """Fetch recent submissions for a user."""
        result = await self._get(
            "user.status", {"handle": handle, "from": 1, "count": count}
        )
        return [dict(item) for item in (result or [])]
