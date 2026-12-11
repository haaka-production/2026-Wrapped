"""Async HTTP client for official GitHub REST and GraphQL APIs."""

from typing import Any

import httpx

GITHUB_REST_URL = "https://api.github.com"
GITHUB_GRAPHQL_URL = "https://api.github.com/graphql"


class GitHubClientError(Exception):
    """Raised when GitHub API returns an error."""


class GitHubClient:
    """Thin async client for GitHub REST + GraphQL APIs."""

    def __init__(self, access_token: str | None = None) -> None:
        self._token = access_token

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "TechRap-2026",
        }
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    async def get_authenticated_user(self) -> dict[str, Any]:
        """Fetch the authenticated user's profile via REST."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{GITHUB_REST_URL}/user",
                headers=self._headers(),
            )
        if resp.status_code >= 400:
            raise GitHubClientError(f"GitHub API error: {resp.status_code}")
        return dict(resp.json())

    async def get_user_by_username(self, username: str) -> dict[str, Any]:
        """Fetch a public GitHub user profile via REST."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{GITHUB_REST_URL}/users/{username}",
                headers=self._headers(),
            )
        if resp.status_code >= 400:
            raise GitHubClientError(f"GitHub user lookup failed: {resp.status_code}")
        return dict(resp.json())

    async def list_public_repos(self, username: str) -> list[dict[str, Any]]:
        """Fetch public repositories for a GitHub username via REST."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{GITHUB_REST_URL}/users/{username}/repos",
                headers=self._headers(),
                params={"sort": "updated", "per_page": 100, "type": "owner"},
            )
        if resp.status_code >= 400:
            raise GitHubClientError(
                f"GitHub public repos lookup failed: {resp.status_code}"
            )
        return [dict(repo) for repo in (resp.json() or [])]

    async def list_public_events(self, username: str) -> list[dict[str, Any]]:
        """Fetch recent public events (~90 days, max 300) for a GitHub username."""
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                f"{GITHUB_REST_URL}/users/{username}/events/public",
                headers=self._headers(),
                params={"per_page": 100},
            )
        if resp.status_code >= 400:
            raise GitHubClientError(
                f"GitHub public events lookup failed: {resp.status_code}"
            )
        return [dict(ev) for ev in (resp.json() or [])]

    async def fetch_contributions_graphql(
        self, login: str, start_iso: str, end_iso: str
    ) -> dict[str, Any]:
        """Fetch contribution calendar and PR/issue counts via GitHub GraphQL."""
        if not self._token:
            return {}

        query = """
        query($login: String!, $from: DateTime!, $to: DateTime!) {
          user(login: $login) {
            contributionsCollection(from: $from, to: $to) {
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                  }
                }
              }
            }
            repositories(
              first: 50
              ownerAffiliations: OWNER
              orderBy: {field: UPDATED_AT, direction: DESC}
            ) {
              nodes {
                name
                url
                stargazerCount
                createdAt
                primaryLanguage {
                  name
                }
              }
            }
          }
        }
        """
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                GITHUB_GRAPHQL_URL,
                headers=self._headers(),
                json={
                    "query": query,
                    "variables": {
                        "login": login,
                        "from": f"{start_iso}T00:00:00Z",
                        "to": f"{end_iso}T23:59:59Z",
                    },
                },
            )
        if resp.status_code >= 400:
            raise GitHubClientError(f"GitHub GraphQL error: {resp.status_code}")
        data = resp.json()
        if data.get("errors"):
            raise GitHubClientError("GitHub GraphQL returned query errors.")
        return dict(data.get("data", {}).get("user") or {})
