"""Stack Overflow PlatformAdapter implementation."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.stackoverflow.client import StackOverflowClient
from techrap.integrations.stackoverflow.normalizer import (
    normalize_stackoverflow_activity,
)


class StackOverflowAdapter(PlatformAdapter):
    """Official Stack Exchange public API integration."""

    capability = PlatformCapability(
        id="stackoverflow",
        name="Stack Overflow",
        category="community",
        website="https://stackoverflow.com",
        integration_level=IntegrationLevel.OFFICIAL_API,
        auth_methods=[AuthMethod.PUBLIC_PROFILE],
        supports_manual_linking=True,
        supported_metrics=["reputation", "answers", "badges"],
        historical_coverage=HistoricalCoverage.MIXED,
        rate_limit_info="Stack Exchange API (300 req/day unauthenticated)",
        sync_frequency="Daily",
        allowed_hosts=["stackoverflow.com"],
        limitations=(
            "Requires numeric Stack Overflow user ID. Reputation and badges are "
            "lifetime totals; answers are filtered by creation timestamp."
        ),
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Validate Stack Overflow numeric user ID."""
        self.credentials = credentials
        user_id = str(credentials.get("username", "")).strip()
        if not user_id.isdigit():
            raise ValueError("Stack Overflow numeric user ID is required.")
        user = await StackOverflowClient().get_user_by_id(user_id)
        return {
            "platform_user_id": str(user["user_id"]),
            "username": str(user.get("display_name") or user_id),
            "profile_url": str(
                user.get("link") or f"https://stackoverflow.com/users/{user_id}"
            ),
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Fetch Stack Overflow user profile."""
        user_id = str(self.credentials["username"])
        return await StackOverflowClient().get_user_by_id(user_id)

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch user profile and recent answers."""
        user_id = str(self.credentials["username"])
        client = StackOverflowClient()
        user = await client.get_user_by_id(user_id)
        answers = await client.get_user_answers(user_id)
        return [
            {
                "start_date": start_date,
                "end_date": end_date,
                "user": user,
                "answers": answers,
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize Stack Overflow answers and reputation."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        return normalize_stackoverflow_activity(items)
