"""Normalizer for Stack Overflow reputation and answers."""

from datetime import UTC, datetime
from typing import Any

from techrap.integrations.base import (
    MetricKind,
    NormalizedActivityEvent,
    NormalizedSnapshotMetric,
)


def normalize_stackoverflow_activity(raw_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize Stack Overflow answers and lifetime reputation."""
    events: list[dict[str, Any]] = []
    snapshots: list[dict[str, Any]] = []

    for item in raw_items:
        start_date = str(item.get("start_date", "2026-01-01"))
        end_date = str(item.get("end_date", "2026-12-31"))
        target_year = int(start_date[:4])
        user = item.get("user") or {}

        for ans in item.get("answers", []):
            ts = int(ans.get("creation_date", 0))
            ans_id = ans.get("answer_id")
            if not ans_id or ts <= 0:
                continue
            dt = datetime.fromtimestamp(ts, tz=UTC)
            date_str = dt.strftime("%Y-%m-%d")
            if not (start_date <= date_str <= end_date):
                continue
            events.append(
                NormalizedActivityEvent(
                    platform="stackoverflow",
                    event_type="answer_posted",
                    event_id=f"so-ans-{ans_id}",
                    occurred_at=dt.isoformat(),
                    year=dt.year,
                    month=dt.month,
                    metadata={"score": int(ans.get("score", 0))},
                    source_url=f"https://stackoverflow.com/a/{ans_id}",
                    is_verified=True,
                ).model_dump()
            )

        snapshots.append(
            NormalizedSnapshotMetric(
                platform="stackoverflow",
                period_key=datetime.now(UTC).strftime("%Y-%m"),
                year=target_year,
                kind=MetricKind.LIFETIME_TOTAL,
                metrics={
                    "reputation": user.get("reputation"),
                    "badge_counts": user.get("badge_counts"),
                },
            ).model_dump()
        )

    return {"events": events, "snapshots": snapshots}
