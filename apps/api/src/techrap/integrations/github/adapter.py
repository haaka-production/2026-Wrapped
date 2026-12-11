"""GitHub PlatformAdapter implementation."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.github.client import GitHubClient
from techrap.integrations.github.normalizer import normalize_github_activity


class GitHubAdapter(PlatformAdapter):
    """Official GitHub REST + GraphQL integration."""

    capability = PlatformCapability(
        id="github",
        name="GitHub",
        category="coding",
        website="https://github.com",
        integration_level=IntegrationLevel.OAUTH,
        auth_methods=[AuthMethod.OAUTH, AuthMethod.API_KEY, AuthMethod.PUBLIC_PROFILE],
        supports_manual_linking=True,
        supported_metrics=[
            "contributions",
            "commits",
            "repositories",
            "pull_requests",
            "issues",
            "stars",
            "languages",
        ],
        historical_coverage=HistoricalCoverage.EVENT_LEVEL,
        rate_limit_info="5,000 requests/hour (authenticated)",
        sync_frequency="Every 6-12 hours",
        allowed_hosts=["github.com"],
        limitations=(
            "Private repository contributions require OAuth or an authorized token."
        ),
    )

    def _client(self) -> GitHubClient:
        token = self.credentials.get("access_token") or self.credentials.get("api_key")
        return GitHubClient(access_token=str(token) if token else None)

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Validate GitHub token or public username."""
        self.credentials = credentials
        client = self._client()
        token = credentials.get("access_token") or credentials.get("api_key")
        if token:
            user = await client.get_authenticated_user()
        else:
            username = str(credentials.get("username", "")).strip()
            if not username:
                raise ValueError("GitHub username or access token is required.")
            user = await client.get_user_by_username(username)

        return {
            "platform_user_id": str(user["id"]),
            "username": str(user["login"]),
            "profile_url": str(user["html_url"]),
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Fetch GitHub user profile."""
        client = self._client()
        token = self.credentials.get("access_token") or self.credentials.get("api_key")
        if token:
            return await client.get_authenticated_user()
        return await client.get_user_by_username(str(self.credentials["username"]))

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch contribution calendar and repositories for [start_date, end_date]."""
        client = self._client()
        login = str(self.credentials.get("username", ""))
        if not login:
            profile = await self.fetch_profile()
            login = str(profile["login"])

        token = self.credentials.get("access_token") or self.credentials.get("api_key")
        if token:
            user_data = await client.fetch_contributions_graphql(
                login, start_date, end_date
            )
            contrib = user_data.get("contributionsCollection") or {}
            calendar = contrib.get("contributionCalendar") or {}
            days: list[dict[str, Any]] = []
            for week in calendar.get("weeks", []):
                days.extend(week.get("contributionDays", []))

            repos = (user_data.get("repositories") or {}).get("nodes") or []
            return [
                {
                    "login": login,
                    "start_date": start_date,
                    "end_date": end_date,
                    "contribution_days": days,
                    "repositories": repos,
                    "total_contributions": int(calendar.get("totalContributions", 0)),
                    "pull_requests_count": int(
                        contrib.get("totalPullRequestContributions", 0)
                    ),
                    "issues_count": int(contrib.get("totalIssueContributions", 0)),
                }
            ]

        public_repos = await client.list_public_repos(login)
        public_events = await client.list_public_events(login)
        return [
            {
                "login": login,
                "start_date": start_date,
                "end_date": end_date,
                "public_repos": public_repos,
                "public_events": public_events,
                "historical_completeness": "partial",
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize GitHub raw activity into events and snapshots."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        return normalize_github_activity(items)
