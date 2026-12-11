"""Async HTTP client for Stack Exchange (Stack Overflow) public API."""

from typing import Any

import httpx

SE_API_BASE = "https://api.stackexchange.com/2.3"


class StackOverflowClientError(Exception):
    """Raised when Stack Exchange API fails."""


class StackOverflowClient:
    """Client for Stack Overflow user and answers endpoints."""

    async def get_user_by_id(self, user_id: str) -> dict[str, Any]:
        """Fetch Stack Overflow user by numeric user ID."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{SE_API_BASE}/users/{user_id}",
                params={"site": "stackoverflow"},
            )
        if resp.status_code >= 400:
            raise StackOverflowClientError(
                f"Stack Overflow API error: {resp.status_code}"
            )
        items = resp.json().get("items") or []
        if not items:
            raise StackOverflowClientError(
                f"Stack Overflow user '{user_id}' not found."
            )
        return dict(items[0])

    async def get_user_answers(self, user_id: str) -> list[dict[str, Any]]:
        """Fetch recent answers posted by the user."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{SE_API_BASE}/users/{user_id}/answers",
                params={"site": "stackoverflow", "pagesize": 100, "sort": "creation"},
            )
        if resp.status_code >= 400:
            raise StackOverflowClientError(
                f"Stack Overflow answers error: {resp.status_code}"
            )
        return [dict(a) for a in (resp.json().get("items") or [])]
