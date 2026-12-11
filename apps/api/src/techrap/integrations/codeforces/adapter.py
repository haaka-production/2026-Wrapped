"""Codeforces PlatformAdapter implementation."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.codeforces.client import CodeforcesClient
from techrap.integrations.codeforces.normalizer import normalize_codeforces_activity


class CodeforcesAdapter(PlatformAdapter):
    """Official Codeforces Public API integration."""

    capability = PlatformCapability(
        id="codeforces",
        name="Codeforces",
        category="competitive",
        website="https://codeforces.com",
        integration_level=IntegrationLevel.OFFICIAL_API,
        auth_methods=[AuthMethod.PUBLIC_PROFILE],
        supports_manual_linking=True,
        supported_metrics=[
            "rating",
            "max_rating",
            "contests",
            "submissions",
            "problems_solved",
        ],
        historical_coverage=HistoricalCoverage.EVENT_LEVEL,
        rate_limit_info="Public API (max 1 req / 2 seconds recommended)",
        sync_frequency="Daily",
        allowed_hosts=["codeforces.com"],
        limitations=(
            "Recent submissions fetch is capped at the latest 500 submissions per sync."
        ),
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Validate Codeforces handle via public user.info endpoint."""
        self.credentials = credentials
        handle = str(credentials.get("username", "")).strip()
        if not handle:
            raise ValueError("Codeforces handle is required.")
        info = await CodeforcesClient().get_user_info(handle)
        canonical_handle = str(info["handle"])
        return {
            "platform_user_id": canonical_handle,
            "username": canonical_handle,
            "profile_url": f"https://codeforces.com/profile/{canonical_handle}",
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Fetch Codeforces user.info."""
        handle = str(self.credentials["username"])
        return await CodeforcesClient().get_user_info(handle)

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch user info, contest rating history, and submissions."""
        handle = str(self.credentials["username"])
        client = CodeforcesClient()
        user_info = await client.get_user_info(handle)
        ratings = await client.get_user_rating(handle)
        submissions = await client.get_user_status(handle)
        return [
            {
                "handle": handle,
                "start_date": start_date,
                "end_date": end_date,
                "user_info": user_info,
                "ratings": ratings,
                "submissions": submissions,
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize Codeforces submissions and contests."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        return normalize_codeforces_activity(items)
