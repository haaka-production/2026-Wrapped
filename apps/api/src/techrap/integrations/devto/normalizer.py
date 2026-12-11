"""Normalizer for Dev.to published articles."""

from datetime import datetime
from typing import Any

from techrap.integrations.base import (
    MetricKind,
    NormalizedActivityEvent,
    NormalizedSnapshotMetric,
)


def normalize_devto_activity(raw_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize Dev.to articles into `article_published` events."""
    events: list[dict[str, Any]] = []
    snapshots: list[dict[str, Any]] = []

    for item in raw_items:
        start_date = str(item.get("start_date", "2026-01-01"))
        end_date = str(item.get("end_date", "2026-12-31"))
        target_year = int(start_date[:4])
        articles = item.get("articles", [])
        in_period = 0

        for art in articles:
            published_at = str(art.get("published_at") or "")
            art_id = str(art.get("id") or "")
            if not art_id or len(published_at) < 10:
                continue
            if not (start_date <= published_at[:10] <= end_date):
                continue
            in_period += 1
            dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            events.append(
                NormalizedActivityEvent(
                    platform="devto",
                    event_type="article_published",
                    event_id=f"devto-art-{art_id}",
                    occurred_at=dt.isoformat(),
                    year=dt.year,
                    month=dt.month,
                    metadata={
                        "title": art.get("title"),
                        "reactions": int(art.get("positive_reactions_count", 0)),
                    },
                    source_url=art.get("url"),
                    is_verified=True,
                ).model_dump()
            )

        snapshots.append(
            NormalizedSnapshotMetric(
                platform="devto",
                period_key=str(target_year),
                year=target_year,
                kind=MetricKind.PERIOD_ACTIVITY,
                metrics={"articles_published": in_period},
            ).model_dump()
        )

    return {"events": events, "snapshots": snapshots}
