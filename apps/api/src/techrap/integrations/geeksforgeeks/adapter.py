"""GeeksforGeeks PlatformAdapter implementation (public profile / manual)."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.geeksforgeeks.normalizer import (
    normalize_geeksforgeeks_activity,
)


class GeeksForGeeksAdapter(PlatformAdapter):
    """GeeksforGeeks profile linking and manual statistics integration."""

    capability = PlatformCapability(
        id="geeksforgeeks",
        name="GeeksforGeeks",
        category="competitive",
        website="https://www.geeksforgeeks.org",
        integration_level=IntegrationLevel.MANUAL_IMPORT,
        auth_methods=[AuthMethod.PUBLIC_PROFILE, AuthMethod.MANUAL],
        supports_manual_linking=True,
        supported_metrics=["problems_solved_lifetime", "coding_score"],
        historical_coverage=HistoricalCoverage.LIFETIME_ONLY,
        rate_limit_info="Manual / profile link only (no official public API)",
        sync_frequency="Manual",
        allowed_hosts=[
            "geeksforgeeks.org",
            "www.geeksforgeeks.org",
            "auth.geeksforgeeks.org",
        ],
        limitations=(
            "GeeksforGeeks does not provide an official public API. Profile linking "
            "and manual imports record lifetime counters only (user-provided)."
        ),
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Link a GeeksforGeeks username/profile URL."""
        self.credentials = credentials
        username = str(credentials.get("username", "")).strip()
        if not username:
            raise ValueError("GeeksforGeeks username is required.")
        profile_url = str(
            credentials.get("profile_url")
            or f"https://www.geeksforgeeks.org/user/{username}/"
        )
        return {
            "platform_user_id": username,
            "username": username,
            "profile_url": profile_url,
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Return linked GeeksforGeeks profile metadata."""
        username = str(self.credentials.get("username", ""))
        return {
            "username": username,
            "profile_url": f"https://www.geeksforgeeks.org/user/{username}/",
            "is_user_provided": True,
        }

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Return stored manual/profile metadata for normalization."""
        return [
            {
                "username": self.credentials.get("username", ""),
                "start_date": start_date,
                "end_date": end_date,
                "problems_solved": self.credentials.get("problems_solved"),
                "coding_score": self.credentials.get("coding_score"),
                "is_user_provided": True,
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize GeeksforGeeks data as lifetime_total."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        return normalize_geeksforgeeks_activity(items)
