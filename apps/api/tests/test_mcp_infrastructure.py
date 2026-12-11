"""Phase 1 tests: centralized FastMCP server, tools, public GitHub REST, and client."""

from unittest.mock import AsyncMock, patch

from techrap.mcp.client import TechRapMCPClient
from techrap.mcp.server import mcp


async def test_mcp_tool_discovery_and_catalog() -> None:
    """MCP server exposes discovery, generic, and working platform tools only."""
    client = TechRapMCPClient(mcp)
    tools = await client.list_tools()

    assert "list_supported_platforms" in tools
    assert "discover_public_profiles" in tools
    assert "validate_public_profile" in tools
    assert "fetch_public_activity" in tools
    assert "get_github_stats" in tools
    assert "get_codeforces_stats" in tools
    # PyPI stub must not be exposed as a working tool
    assert "get_pypi_stats" not in tools

    platforms = await client.call_tool("list_supported_platforms")
    ids = {p["id"] for p in platforms}
    assert {"github", "codeforces", "leetcode", "devto", "huggingface"} <= ids


async def test_mcp_validate_profile_and_ssrf_guard() -> None:
    """MCP profile validation blocks private/disallowed URLs and accepts valid ones."""
    client = TechRapMCPClient(mcp)

    bad_ip = await client.call_tool(
        "validate_public_profile",
        {"platform": "github", "username_or_url": "http://127.0.0.1/octocat"},
    )
    assert bad_ip["valid"] is False

    bad_host = await client.call_tool(
        "validate_public_profile",
        {"platform": "github", "username_or_url": "https://evil.example.com/octocat"},
    )
    assert bad_host["valid"] is False

    good_url = await client.call_tool(
        "validate_public_profile",
        {"platform": "github", "username_or_url": "https://github.com/octocat"},
    )
    assert good_url["valid"] is True
    assert good_url["username"] == "octocat"


async def test_mcp_discover_public_profiles_from_github() -> None:
    """discover_public_profiles extracts linked accounts from GitHub blog/bio."""
    client = TechRapMCPClient(mcp)
    with patch(
        "techrap.mcp.server.GitHubClient.get_user_by_username",
        new=AsyncMock(
            return_value={
                "login": "ada",
                "blog": "https://dev.to/ada_dev",
                "bio": "CP at https://codeforces.com/profile/ada_cf and https://leetcode.com/u/ada_lc/",
            }
        ),
    ):
        res = await client.call_tool(
            "discover_public_profiles", {"github_username_or_url": "ada"}
        )

    assert res["status"] == "success"
    found = {p["platform"]: p["username"] for p in res["profiles"]}
    assert found["devto"] == "ada_dev"
    assert found["codeforces"] == "ada_cf"
    assert found["leetcode"] == "ada_lc"


async def test_mcp_github_public_rest_without_tokens() -> None:
    """GitHub MCP tool fetches public REST repos & events without OAuth tokens."""
    client = TechRapMCPClient(mcp)
    with (
        patch(
            "techrap.integrations.github.adapter.GitHubClient.get_user_by_username",
            new=AsyncMock(
                return_value={
                    "id": 99,
                    "login": "pubdev",
                    "html_url": "https://github.com/pubdev",
                }
            ),
        ),
        patch(
            "techrap.integrations.github.adapter.GitHubClient.list_public_repos",
            new=AsyncMock(
                return_value=[
                    {
                        "name": "open-cli",
                        "created_at": "2026-04-10T10:00:00Z",
                        "language": "Python",
                        "stargazers_count": 15,
                        "html_url": "https://github.com/pubdev/open-cli",
                    }
                ]
            ),
        ),
        patch(
            "techrap.integrations.github.adapter.GitHubClient.list_public_events",
            new=AsyncMock(
                return_value=[
                    {
                        "id": "ev1",
                        "type": "PushEvent",
                        "created_at": "2026-11-20T12:00:00Z",
                        "repo": {"name": "pubdev/open-cli"},
                        "payload": {"size": 3, "commits": [{}, {}, {}]},
                    }
                ]
            ),
        ),
    ):
        res = await client.fetch_public_activity("github", "pubdev", year=2026)

    assert res.platform == "github"
    assert res.username == "pubdev"
    assert res.authentication_required is False
    assert res.coverage.completeness == "partial"
    assert res.metrics["events_count"] == 2
