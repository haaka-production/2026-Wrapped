"""Centralized TechRap FastMCP server (Streamable HTTP transport)."""

import os
from typing import Any

from fastmcp import FastMCP

from techrap.core.ssrf import SSRFError
from techrap.integrations.github.client import GitHubClient
from techrap.mcp.schemas import MCPToolResponse
from techrap.mcp.tool_registry import (
    extract_discovered_profiles_from_text,
    invoke_public_platform_fetch,
    list_mcp_catalog,
    validate_public_target,
)

mcp = FastMCP(
    name="techrap-mcp",
    instructions=(
        "Public-data-only MCP server for TechRap 2026. "
        "Fetches only publicly accessible developer profiles and activity."
    ),
)


# ---------------------------------------------------------------------------
# Platform Discovery Tools
# ---------------------------------------------------------------------------


@mcp.tool
async def list_supported_platforms() -> list[dict[str, Any]]:
    """List all public-data platforms supported by TechRap MCP."""
    return [entry.model_dump() for entry in list_mcp_catalog()]


@mcp.tool
async def get_platform_capabilities(platform: str) -> dict[str, Any]:
    """Return capability and limitation metadata for a specific platform."""
    pid = platform.strip().lower()
    for entry in list_mcp_catalog():
        if entry.id == pid:
            return entry.model_dump()
    return {"error": f"Unsupported platform: {platform}", "status": "not_found"}


@mcp.tool
async def validate_public_profile(
    platform: str, username_or_url: str
) -> dict[str, Any]:
    """Validate a public username or profile URL against SSRF and host rules."""
    try:
        pid, username, validated_url = validate_public_target(platform, username_or_url)
        return {
            "valid": True,
            "platform": pid,
            "username": username,
            "profile_url": validated_url,
        }
    except (ValueError, SSRFError) as exc:
        return {"valid": False, "error": str(exc)}


@mcp.tool
async def discover_public_profiles(github_username_or_url: str) -> dict[str, Any]:
    """Discover reliably linked public profiles from a developer's GitHub profile."""
    try:
        _pid, username, _url = validate_public_target("github", github_username_or_url)
    except (ValueError, SSRFError) as exc:
        return {"status": "invalid_input", "error": str(exc), "profiles": []}

    try:
        profile = await GitHubClient().get_user_by_username(username)
    except Exception as exc:
        return {"status": "not_found", "error": str(exc), "profiles": []}

    discovered = extract_discovered_profiles_from_text(
        str(profile.get("blog") or ""),
        str(profile.get("bio") or ""),
    )
    return {
        "status": "success",
        "source_platform": "github",
        "source_username": str(profile.get("login") or username),
        "profiles": [p.model_dump() for p in discovered],
    }


# ---------------------------------------------------------------------------
# Generic Public Platform Data Retrieval Tools
# ---------------------------------------------------------------------------


@mcp.tool
async def fetch_public_profile(
    platform: str, username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Fetch public profile metadata for a supported platform."""
    res: MCPToolResponse = await invoke_public_platform_fetch(
        platform, username_or_url, year=year, mode="profile"
    )
    return res.model_dump()


@mcp.tool
async def fetch_public_activity(
    platform: str, username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Fetch and normalize public activity and snapshots for a platform."""
    res: MCPToolResponse = await invoke_public_platform_fetch(
        platform, username_or_url, year=year, mode="activity"
    )
    return res.model_dump()


@mcp.tool
async def fetch_public_repositories(
    username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Fetch public repositories and languages from GitHub without tokens."""
    res = await invoke_public_platform_fetch(
        "github", username_or_url, year=year, mode="activity"
    )
    events = [
        ev
        for ev in res.data.get("events", [])
        if ev.get("event_type") == "repository_created"
    ]
    res.data = {"repositories": events}
    res.metrics = {"repositories_count": len(events)}
    return res.model_dump()


@mcp.tool
async def fetch_public_contributions(
    username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Fetch available public commit/PR/issue events from GitHub."""
    return await fetch_public_activity("github", username_or_url, year=year)


@mcp.tool
async def fetch_public_achievements(
    platform: str, username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Fetch public competitive/community milestones and snapshots."""
    return await fetch_public_activity(platform, username_or_url, year=year)


@mcp.tool
async def fetch_public_packages(
    username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Fetch public packages published on npm by maintainer username."""
    return await fetch_public_activity("npm", username_or_url, year=year)


# ---------------------------------------------------------------------------
# Platform-Specific Tools (working public-data implementations only)
# ---------------------------------------------------------------------------


@mcp.tool
async def get_github_stats(username_or_url: str, year: int = 2026) -> dict[str, Any]:
    """Get public GitHub profile, repositories, and recent public events."""
    return await fetch_public_activity("github", username_or_url, year=year)


@mcp.tool
async def get_leetcode_stats(username_or_url: str, year: int = 2026) -> dict[str, Any]:
    """Get public LeetCode profile, lifetime solved totals, and calendar."""
    return await fetch_public_activity("leetcode", username_or_url, year=year)


@mcp.tool
async def get_gfg_stats(username_or_url: str, year: int = 2026) -> dict[str, Any]:
    """Get GeeksforGeeks public profile link / lifetime stats."""
    return await fetch_public_activity("geeksforgeeks", username_or_url, year=year)


@mcp.tool
async def get_codeforces_stats(
    username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Get public Codeforces rating, contests, and accepted submissions."""
    return await fetch_public_activity("codeforces", username_or_url, year=year)


@mcp.tool
async def get_devto_stats(username_or_url: str, year: int = 2026) -> dict[str, Any]:
    """Get public Dev.to published articles and reactions."""
    return await fetch_public_activity("devto", username_or_url, year=year)


@mcp.tool
async def get_huggingface_stats(
    username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Get public Hugging Face models, Spaces, and datasets."""
    return await fetch_public_activity("huggingface", username_or_url, year=year)


@mcp.tool
async def get_stackoverflow_stats(
    username_or_url: str, year: int = 2026
) -> dict[str, Any]:
    """Get public Stack Overflow reputation, badges, and recent answers."""
    return await fetch_public_activity("stackoverflow", username_or_url, year=year)


@mcp.tool
async def get_npm_stats(username_or_url: str, year: int = 2026) -> dict[str, Any]:
    """Get public npm packages maintained by username."""
    return await fetch_public_activity("npm", username_or_url, year=year)


@mcp.tool
async def get_kaggle_stats(username_or_url: str, year: int = 2026) -> dict[str, Any]:
    """Get Kaggle public profile link metadata."""
    return await fetch_public_activity("kaggle", username_or_url, year=year)


def main() -> None:
    """Run the centralized TechRap MCP server using Streamable HTTP transport."""
    host = os.getenv("MCP_HOST", "127.0.0.1")
    port = int(os.getenv("MCP_PORT", "8100"))
    mcp.run(transport="streamable-http", host=host, port=port)


if __name__ == "__main__":
    main()
