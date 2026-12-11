"""LeetCode PlatformAdapter implementation."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.leetcode.client import LeetCodeClient
from techrap.integrations.leetcode.normalizer import normalize_leetcode_activity


class LeetCodeAdapter(PlatformAdapter):
    """Public LeetCode profile integration."""

    capability = PlatformCapability(
        id="leetcode",
        name="LeetCode",
        category="competitive",
        website="https://leetcode.com",
        integration_level=IntegrationLevel.PUBLIC_PROFILE,
        auth_methods=[AuthMethod.PUBLIC_PROFILE, AuthMethod.MANUAL],
        supports_manual_linking=True,
        supported_metrics=[
            "total_solved_lifetime",
            "easy_medium_hard_lifetime",
            "contest_rating",
            "badges",
            "submission_calendar",
        ],
        historical_coverage=HistoricalCoverage.MIXED,
        rate_limit_info="Public GraphQL endpoint; sync daily",
        sync_frequency="Daily",
        allowed_hosts=["leetcode.com"],
        limitations=(
            "Problem solved totals are lifetime counters, not annual deltas. "
            "Annual activity is derived only from submission calendar timestamps."
        ),
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Validate LeetCode username against public profile."""
        self.credentials = credentials
        username = str(credentials.get("username", "")).strip()
        if not username:
            raise ValueError("LeetCode username is required.")
        client = LeetCodeClient()
        data = await client.get_user_profile(username)
        matched = data["matchedUser"]
        return {
            "platform_user_id": str(matched["username"]),
            "username": str(matched["username"]),
            "profile_url": f"https://leetcode.com/u/{matched['username']}/",
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Fetch public LeetCode profile."""
        username = str(self.credentials["username"])
        return await LeetCodeClient().get_user_profile(username)

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch LeetCode profile and submission calendar."""
        profile = await self.fetch_profile()
        profile["start_date"] = start_date
        profile["end_date"] = end_date
        return [profile]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize LeetCode data into events and lifetime snapshots."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        return normalize_leetcode_activity(items)
