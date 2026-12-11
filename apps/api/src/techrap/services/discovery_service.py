"""Public profile discovery service invoking TechRap MCP."""

from typing import Any

from techrap.core.config import Settings
from techrap.mcp.client import TechRapMCPClient
from techrap.mcp.server import mcp


def get_mcp_client(settings: Settings) -> TechRapMCPClient:
    """Return an MCP client targeting the configured server or in-process MCP."""
    target: Any = settings.mcp_server_url if settings.app_env == "production" else mcp
    return TechRapMCPClient(
        target,
        timeout_seconds=settings.mcp_timeout_seconds,
    )


class DiscoveryService:
    """Discovers publicly linked developer profiles via TechRap MCP."""

    def __init__(self, settings: Settings) -> None:
        self._client = get_mcp_client(settings)

    async def discover(self, platform: str, username_or_url: str) -> dict[str, Any]:
        """Discover linked public profiles from a supported source profile."""
        pid = platform.strip().lower()
        if pid != "github":
            return {
                "status": "unsupported",
                "source_platform": pid,
                "source_username": username_or_url,
                "profiles": [],
            }
        return await self._client.discover_public_profiles(username_or_url)
