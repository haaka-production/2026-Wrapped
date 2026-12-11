"""Normalizer for Hugging Face models, Spaces, and datasets."""

from datetime import datetime
from typing import Any

from techrap.integrations.base import (
    MetricKind,
    NormalizedActivityEvent,
    NormalizedSnapshotMetric,
)


def normalize_huggingface_activity(raw_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize Hugging Face items into events and captured totals."""
    events: list[dict[str, Any]] = []
    snapshots: list[dict[str, Any]] = []

    for item in raw_items:
        start_date = str(item.get("start_date", "2026-01-01"))
        end_date = str(item.get("end_date", "2026-12-31"))
        target_year = int(start_date[:4])
        models = item.get("models", [])
        spaces = item.get("spaces", [])
        datasets = item.get("datasets", [])

        for kind, entries in (
            ("model", models),
            ("space", spaces),
            ("dataset", datasets),
        ):
            for entry in entries:
                created_at = str(entry.get("createdAt") or "")
                item_id = str(entry.get("id") or "")
                if not item_id or len(created_at) < 10:
                    continue
                if not (start_date <= created_at[:10] <= end_date):
                    continue
                dt = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
                events.append(
                    NormalizedActivityEvent(
                        platform="huggingface",
                        event_type="model_published",
                        event_id=f"hf-{kind}-{item_id}",
                        occurred_at=dt.isoformat(),
                        year=dt.year,
                        month=dt.month,
                        metadata={"kind": kind, "id": item_id},
                        source_url=f"https://huggingface.co/{item_id}",
                        is_verified=True,
                    ).model_dump()
                )

        snapshots.append(
            NormalizedSnapshotMetric(
                platform="huggingface",
                period_key=str(target_year),
                year=target_year,
                kind=MetricKind.CAPTURED_TOTAL,
                metrics={
                    "models_count": len(models),
                    "spaces_count": len(spaces),
                    "datasets_count": len(datasets),
                },
            ).model_dump()
        )

    return {"events": events, "snapshots": snapshots}
