"""Unit tests for GitHub adapter and normalizer."""

from unittest.mock import AsyncMock, patch

from techrap.integrations.github.adapter import GitHubAdapter


async def test_github_connect_and_normalize() -> None:
    """GitHubAdapter connects via token and normalizes contribution calendar."""
    adapter = GitHubAdapter()
    with patch(
        "techrap.integrations.github.adapter.GitHubClient.get_authenticated_user",
        new=AsyncMock(
            return_value={
                "id": 42,
                "login": "octocat",
                "html_url": "https://github.com/octocat",
            }
        ),
    ):
        meta = await adapter.connect({"api_key": "ghp_mock_token"})
    assert meta["username"] == "octocat"
    assert meta["platform_user_id"] == "42"

    normalized = await adapter.normalize(
        {
            "login": "octocat",
            "start_date": "2026-01-01",
            "end_date": "2026-12-31",
            "contribution_days": [
                {"date": "2026-03-10", "contributionCount": 5},
                {"date": "2026-03-11", "contributionCount": 0},
            ],
            "repositories": [
                {
                    "name": "techrap",
                    "url": "https://github.com/octocat/techrap",
                    "stargazerCount": 12,
                    "createdAt": "2026-02-01T10:00:00Z",
                    "primaryLanguage": {"name": "Python"},
                }
            ],
            "total_contributions": 5,
            "pull_requests_count": 2,
            "issues_count": 1,
        }
    )
    assert len(normalized["events"]) == 2
    assert normalized["snapshots"][0]["kind"] == "period_activity"
