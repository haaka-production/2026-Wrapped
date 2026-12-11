"""Normalizer for GeeksforGeeks profile & user-provided lifetime stats."""

from datetime import UTC, datetime
from typing import Any

from techrap.integrations.base import MetricKind, NormalizedSnapshotMetric


def normalize_geeksforgeeks_activity(raw_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize GeeksforGeeks lifetime stats without inventing annual activity."""
    snapshots: list[dict[str, Any]] = []
    for item in raw_items:
        target_year = int(str(item.get("start_date", "2026"))[:4])
        metrics: dict[str, Any] = {
            "problems_solved_lifetime": item.get("problems_solved"),
            "coding_score": item.get("coding_score"),
            "is_user_provided": bool(item.get("is_user_provided", True)),
        }
        snapshots.append(
            NormalizedSnapshotMetric(
                platform="geeksforgeeks",
                period_key=datetime.now(UTC).strftime("%Y-%m"),
                year=target_year,
                kind=MetricKind.LIFETIME_TOTAL,
                metrics=metrics,
            ).model_dump()
        )
    return {"events": [], "snapshots": snapshots}
