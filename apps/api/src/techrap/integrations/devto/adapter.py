"""Dev.to PlatformAdapter implementation."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.devto.client import DevToClient
from techrap.integrations.devto.normalizer import normalize_devto_activity


class DevToAdapter(PlatformAdapter):
    """Official Dev.to public API integration."""

    capability = PlatformCapability(
        id="devto",
        name="Dev.to",
        category="community",
        website="https://dev.to",
        integration_level=IntegrationLevel.OFFICIAL_API,
        auth_methods=[AuthMethod.PUBLIC_PROFILE],
        supports_manual_linking=True,
        supported_metrics=["articles", "reactions"],
        historical_coverage=HistoricalCoverage.EVENT_LEVEL,
        rate_limit_info="Forem public API rate limits",
        sync_frequency="Daily",
        allowed_hosts=["dev.to"],
        limitations="Publicly published articles only; draft articles are excluded.",
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Validate Dev.to username."""
        self.credentials = credentials
        username = str(credentials.get("username", "")).strip()
        if not username:
            raise ValueError("Dev.to username is required.")
        await DevToClient().get_articles(username)
        return {
            "platform_user_id": username,
            "username": username,
            "profile_url": f"https://dev.to/{username}",
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Return Dev.to profile metadata."""
        username = str(self.credentials["username"])
        return {"username": username, "profile_url": f"https://dev.to/{username}"}

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch published Dev.to articles."""
        username = str(self.credentials["username"])
        articles = await DevToClient().get_articles(username)
        return [
            {
                "username": username,
                "start_date": start_date,
                "end_date": end_date,
                "articles": articles,
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize Dev.to articles."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        return normalize_devto_activity(items)
