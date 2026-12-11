"""Async HTTP client for npm public registry search API."""

from typing import Any

import httpx

NPM_SEARCH_URL = "https://registry.npmjs.org/-/v1/search"


class NpmClient:
    """Client for npm public registry packages by maintainer."""

    async def get_packages_by_maintainer(self, username: str) -> list[dict[str, Any]]:
        """Search public npm packages maintained by `username`."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                NPM_SEARCH_URL,
                params={"text": f"maintainer:{username}", "size": 50},
            )
        if resp.status_code >= 400:
            return []
        return [
            dict(obj.get("package") or {}) for obj in (resp.json().get("objects") or [])
        ]
