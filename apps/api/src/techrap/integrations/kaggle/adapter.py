"""Kaggle PlatformAdapter implementation (public profile / manual)."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    MetricKind,
    NormalizedSnapshotMetric,
    PlatformAdapter,
    PlatformCapability,
)


class KaggleAdapter(PlatformAdapter):
    """Kaggle public profile & manual AI/ML stats integration."""

    capability = PlatformCapability(
        id="kaggle",
        name="Kaggle",
        category="ai_ml",
        website="https://www.kaggle.com",
        integration_level=IntegrationLevel.PUBLIC_PROFILE,
        auth_methods=[AuthMethod.PUBLIC_PROFILE, AuthMethod.MANUAL],
        supports_manual_linking=True,
        supported_metrics=["competitions", "medals", "notebooks"],
        historical_coverage=HistoricalCoverage.LIFETIME_ONLY,
        rate_limit_info="Public profile / manual import",
        sync_frequency="Manual",
        allowed_hosts=["kaggle.com", "www.kaggle.com"],
        limitations=(
            "Kaggle profile stats are lifetime totals unless imported with dates."
        ),
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Link a Kaggle username."""
        self.credentials = credentials
        username = str(credentials.get("username", "")).strip()
        if not username:
            raise ValueError("Kaggle username is required.")
        return {
            "platform_user_id": username,
            "username": username,
            "profile_url": f"https://www.kaggle.com/{username}",
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Return Kaggle profile metadata."""
        username = str(self.credentials["username"])
        return {
            "username": username,
            "profile_url": f"https://www.kaggle.com/{username}",
        }

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Return linked Kaggle metadata."""
        return [
            {
                "username": self.credentials.get("username"),
                "start_date": start_date,
                "end_date": end_date,
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize Kaggle metadata as lifetime_total."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        target_year = int(str(items[0].get("start_date", "2026"))[:4])
        return {
            "events": [],
            "snapshots": [
                NormalizedSnapshotMetric(
                    platform="kaggle",
                    period_key=str(target_year),
                    year=target_year,
                    kind=MetricKind.LIFETIME_TOTAL,
                    metrics={"is_user_provided": True},
                ).model_dump()
            ],
        }
