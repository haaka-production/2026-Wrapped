"""npm PlatformAdapter implementation."""

from datetime import datetime
from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    MetricKind,
    NormalizedActivityEvent,
    NormalizedSnapshotMetric,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.npm.client import NpmClient


class NpmAdapter(PlatformAdapter):
    """Official npm public registry integration."""

    capability = PlatformCapability(
        id="npm",
        name="npm",
        category="cloud",
        website="https://www.npmjs.com",
        integration_level=IntegrationLevel.OFFICIAL_API,
        auth_methods=[AuthMethod.PUBLIC_PROFILE],
        supports_manual_linking=True,
        supported_metrics=["published_packages"],
        historical_coverage=HistoricalCoverage.MIXED,
        rate_limit_info="npm public registry search API",
        sync_frequency="Weekly",
        allowed_hosts=["npmjs.com", "www.npmjs.com"],
        limitations="Tracks public packages where the user is listed as maintainer.",
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Link an npm maintainer username."""
        self.credentials = credentials
        username = str(credentials.get("username", "")).strip()
        if not username:
            raise ValueError("npm username is required.")
        return {
            "platform_user_id": username,
            "username": username,
            "profile_url": f"https://www.npmjs.com/~{username}",
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Return npm maintainer profile metadata."""
        username = str(self.credentials["username"])
        return {
            "username": username,
            "profile_url": f"https://www.npmjs.com/~{username}",
        }

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch packages maintained by the user."""
        username = str(self.credentials["username"])
        packages = await NpmClient().get_packages_by_maintainer(username)
        return [
            {
                "username": username,
                "start_date": start_date,
                "end_date": end_date,
                "packages": packages,
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize npm packages into `package_published` events."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        events: list[dict[str, Any]] = []
        snapshots: list[dict[str, Any]] = []

        for item in items:
            start_date = str(item.get("start_date", "2026-01-01"))
            end_date = str(item.get("end_date", "2026-12-31"))
            target_year = int(start_date[:4])
            packages = item.get("packages", [])

            for pkg in packages:
                name = str(pkg.get("name") or "")
                date_str = str(pkg.get("date") or "")
                if not name or len(date_str) < 10:
                    continue
                if not (start_date <= date_str[:10] <= end_date):
                    continue
                dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                events.append(
                    NormalizedActivityEvent(
                        platform="npm",
                        event_type="package_published",
                        event_id=f"npm-pkg-{name}-{pkg.get('version', 'latest')}",
                        occurred_at=dt.isoformat(),
                        year=dt.year,
                        month=dt.month,
                        metadata={"package": name, "version": pkg.get("version")},
                        source_url=f"https://www.npmjs.com/package/{name}",
                        is_verified=True,
                    ).model_dump()
                )

            snapshots.append(
                NormalizedSnapshotMetric(
                    platform="npm",
                    period_key=str(target_year),
                    year=target_year,
                    kind=MetricKind.CAPTURED_TOTAL,
                    metrics={"packages_maintained": len(packages)},
                ).model_dump()
            )
        return {"events": events, "snapshots": snapshots}
