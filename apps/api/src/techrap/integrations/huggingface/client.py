"""Async HTTP client for the official Hugging Face Hub API."""

from typing import Any

import httpx

HF_API_BASE = "https://huggingface.co/api"


class HuggingFaceClientError(Exception):
    """Raised when Hugging Face Hub API fails."""


class HuggingFaceClient:
    """Client for Hugging Face models, Spaces, and datasets by author."""

    async def get_author_items(self, kind: str, author: str) -> list[dict[str, Any]]:
        """Fetch public models, spaces, or datasets for an author."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{HF_API_BASE}/{kind}",
                params={"author": author, "limit": 50},
            )
        if resp.status_code >= 400:
            raise HuggingFaceClientError(
                f"Hugging Face API error ({kind}): {resp.status_code}"
            )
        return [dict(item) for item in (resp.json() or [])]
