"""FastAPI-side MCP client service for invoking the TechRap MCP server."""

import asyncio
import json
from typing import Any

from fastmcp import Client

from techrap.mcp.schemas import MCPToolResponse


class MCPClientError(Exception):
    """Raised when MCP tool invocation fails after retries."""


class TechRapMCPClient:
    """Invokes TechRap MCP tools over Streamable HTTP (or in-process for tests)."""

    def __init__(
        self,
        target: Any,
        *,
        timeout_seconds: float = 20.0,
        max_retries: int = 2,
    ) -> None:
        self._target = target
        self._timeout = timeout_seconds
        self._max_retries = max_retries

    @staticmethod
    def _extract_result_data(result: Any) -> Any:
        """Normalize FastMCP CallToolResult into Python dict/list."""
        if hasattr(result, "data") and result.data is not None:
            return result.data
        content = getattr(result, "content", None) or []
        for block in content:
            text = getattr(block, "text", None)
            if isinstance(text, str) and text.strip():
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    return {"raw": text}
        return {}

    async def list_tools(self) -> list[str]:
        """Discover tool names exposed by the MCP server."""
        async with Client(self._target, timeout=self._timeout) as client:
            tools = await client.list_tools()
            return [t.name for t in tools]

    async def call_tool(
        self, tool_name: str, arguments: dict[str, Any] | None = None
    ) -> Any:
        """Invoke an MCP tool with timeout and transient retry policy."""
        last_exc: Exception | None = None
        for attempt in range(self._max_retries + 1):
            try:
                async with Client(self._target, timeout=self._timeout) as client:
                    result = await client.call_tool(tool_name, arguments or {})
                    return self._extract_result_data(result)
            except Exception as exc:
                last_exc = exc
                if attempt < self._max_retries:
                    await asyncio.sleep(0.2 * (attempt + 1))
        raise MCPClientError(f"MCP tool '{tool_name}' failed: {last_exc}") from last_exc

    async def fetch_public_activity(
        self, platform: str, username_or_url: str, year: int = 2026
    ) -> MCPToolResponse:
        """Invoke `fetch_public_activity` and validate into MCPToolResponse."""
        data = await self.call_tool(
            "fetch_public_activity",
            {
                "platform": platform,
                "username_or_url": username_or_url,
                "year": year,
            },
        )
        return MCPToolResponse.model_validate(data)

    async def discover_public_profiles(
        self, github_username_or_url: str
    ) -> dict[str, Any]:
        """Invoke `discover_public_profiles` via MCP."""
        data = await self.call_tool(
            "discover_public_profiles",
            {"github_username_or_url": github_username_or_url},
        )
        return dict(data) if isinstance(data, dict) else {"profiles": []}
