"""Normalizer for Codeforces contests, rating history, and accepted submissions."""

from datetime import UTC, datetime
from typing import Any

from techrap.integrations.base import (
    MetricKind,
    NormalizedActivityEvent,
    NormalizedSnapshotMetric,
)


def normalize_codeforces_activity(raw_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize Codeforces submissions and contests within date range."""
    events: list[dict[str, Any]] = []
    snapshots: list[dict[str, Any]] = []

    for item in raw_items:
        handle = str(item.get("handle", ""))
        start_date = str(item.get("start_date", "2026-01-01"))
        end_date = str(item.get("end_date", "2026-12-31"))
        target_year = int(start_date[:4])

        seen_problems: set[str] = set()
        for sub in item.get("submissions", []):
            if sub.get("verdict") != "OK":
                continue
            ts = int(sub.get("creationTimeSeconds", 0))
            dt = datetime.fromtimestamp(ts, tz=UTC)
            date_str = dt.strftime("%Y-%m-%d")
            if not (start_date <= date_str <= end_date):
                continue

            problem = sub.get("problem") or {}
            problem_key = f"{problem.get('contestId')}-{problem.get('index')}"
            if problem_key in seen_problems:
                continue
            seen_problems.add(problem_key)

            events.append(
                NormalizedActivityEvent(
                    platform="codeforces",
                    event_type="problem_solved",
                    event_id=f"cf-prob-{handle}-{problem_key}",
                    occurred_at=dt.isoformat(),
                    year=dt.year,
                    month=dt.month,
                    metadata={
                        "problem_name": problem.get("name"),
                        "rating": problem.get("rating"),
                        "tags": problem.get("tags", []),
                    },
                    source_url=f"https://codeforces.com/profile/{handle}",
                    is_verified=True,
                ).model_dump()
            )

        contests_in_period = 0
        for rating_entry in item.get("ratings", []):
            ts = int(rating_entry.get("ratingUpdateTimeSeconds", 0))
            dt = datetime.fromtimestamp(ts, tz=UTC)
            date_str = dt.strftime("%Y-%m-%d")
            if not (start_date <= date_str <= end_date):
                continue
            contests_in_period += 1
            contest_id = rating_entry.get("contestId")
            events.append(
                NormalizedActivityEvent(
                    platform="codeforces",
                    event_type="contest_participated",
                    event_id=f"cf-contest-{handle}-{contest_id}",
                    occurred_at=dt.isoformat(),
                    year=dt.year,
                    month=dt.month,
                    metadata={
                        "contest_name": rating_entry.get("contestName"),
                        "rank": rating_entry.get("rank"),
                        "old_rating": rating_entry.get("oldRating"),
                        "new_rating": rating_entry.get("newRating"),
                    },
                    source_url=f"https://codeforces.com/contest/{contest_id}",
                    is_verified=True,
                ).model_dump()
            )

        user_info = item.get("user_info") or {}
        snapshots.append(
            NormalizedSnapshotMetric(
                platform="codeforces",
                period_key=str(target_year),
                year=target_year,
                kind=MetricKind.PERIOD_ACTIVITY,
                metrics={
                    "problems_solved_in_period": len(seen_problems),
                    "contests_in_period": contests_in_period,
                    "current_rating": user_info.get("rating"),
                    "max_rating": user_info.get("maxRating"),
                },
            ).model_dump()
        )

    return {"events": events, "snapshots": snapshots}
