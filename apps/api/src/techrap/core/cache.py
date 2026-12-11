"""Optional Redis JSON cache for public platform responses."""

import json
from typing import Any

from redis.asyncio import Redis


class PublicDataCache:
    """Caches public MCP tool responses in Redis with graceful fallback."""

    def __init__(self, redis_url: str, ttl_seconds: int = 3600) -> None:
        self._redis_url = redis_url
        self._ttl = ttl_seconds

    @staticmethod
    def _key(platform: str, username: str, year: int) -> str:
        return f"techrap:mcp:{platform.lower()}:{username.lower()}:{year}"

    async def get(
        self, platform: str, username: str, year: int
    ) -> dict[str, Any] | None:
        """Return cached payload if Redis is reachable and key exists."""
        if not self._redis_url:
            return None
        client: Redis | None = None
        try:
            client = Redis.from_url(
                self._redis_url, socket_connect_timeout=1, socket_timeout=1
            )
            raw = await client.get(self._key(platform, username, year))
            if not raw:
                return None
            return dict(json.loads(raw))
        except Exception:
            return None
        finally:
            if client is not None:
                await client.aclose()

    async def set(
        self, platform: str, username: str, year: int, payload: dict[str, Any]
    ) -> None:
        """Store payload in Redis with TTL, ignoring transient Redis errors."""
        if not self._redis_url:
            return
        client: Redis | None = None
        try:
            client = Redis.from_url(
                self._redis_url, socket_connect_timeout=1, socket_timeout=1
            )
            await client.set(
                self._key(platform, username, year),
                json.dumps(payload),
                ex=self._ttl,
            )
        except Exception:
            return
        finally:
            if client is not None:
                await client.aclose()
