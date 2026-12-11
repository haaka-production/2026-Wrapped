"""Normalizer for LeetCode public profile, language stats, and calendar."""

import json
from datetime import UTC, datetime
from typing import Any

from techrap.integrations.base import (
    MetricKind,
    NormalizedActivityEvent,
    NormalizedSnapshotMetric,
)
from techrap.integrations.leetcode.schemas import (
    LeetCodeContestStats,
    LeetCodeLanguageStat,
    LeetCodeLifetimeStats,
    LeetCodeNormalizedStats,
    LeetCodeStatsMetadata,
)


def parse_language_stats(matched_user: dict[str, Any]) -> list[LeetCodeLanguageStat]:
    """Parse `languageProblemCount` preserving exact language names.

    Note: LeetCode's public `languageProblemCount` field returns `problemsSolved`
    (unique problems solved per language), not per-language submission counts.
    Never sum Python and Python3 or sum languages to compute total_solved.
    """
    raw_langs = matched_user.get("languageProblemCount") or []
    parsed: list[LeetCodeLanguageStat] = []
    for entry in raw_langs:
        name = entry.get("languageName")
        solved = entry.get("problemsSolved")
        if not name:
            continue
        solved_int = int(solved) if solved is not None else None
        parsed.append(
            LeetCodeLanguageStat(
                language=str(name),
                count=solved_int,
                problems_solved=solved_int,
                accepted_submissions=None,
                metric_type="problems_solved",
                verified=solved_int is not None,
            )
        )
    parsed.sort(key=lambda item: item.count or 0, reverse=True)
    return parsed


def build_leetcode_normalized_stats(
    raw_payload: dict[str, Any], *, include_raw: bool = True
) -> LeetCodeNormalizedStats:
    """Build the standardized LeetCode statistics JSON from raw GraphQL data."""
    matched = raw_payload.get("matchedUser") or {}
    username = str(matched.get("username") or "")
    ac_list = (matched.get("submitStatsGlobal") or {}).get("acSubmissionNum") or []

    counts: dict[str, int] = {}
    submissions_all: int | None = None
    for entry in ac_list:
        diff = str(entry.get("difficulty") or "").lower()
        if entry.get("count") is not None:
            counts[diff] = int(entry["count"])
        if diff == "all" and entry.get("submissions") is not None:
            submissions_all = int(entry["submissions"])

    contest = raw_payload.get("userContestRanking") or {}
    rating_val = contest.get("rating")
    attended_val = contest.get("attendedContestsCount")

    return LeetCodeNormalizedStats(
        username=username,
        lifetime_stats=LeetCodeLifetimeStats(
            total_solved=counts.get("all"),
            easy_solved=counts.get("easy"),
            medium_solved=counts.get("medium"),
            hard_solved=counts.get("hard"),
            total_accepted_submissions=submissions_all,
        ),
        language_stats=parse_language_stats(matched),
        contest_stats=LeetCodeContestStats(
            rating=float(rating_val) if rating_val is not None else None,
            contests_attended=int(attended_val) if attended_val is not None else None,
        ),
        metadata=LeetCodeStatsMetadata(
            fetched_at=datetime.now(UTC).isoformat(),
            source="leetcode_graphql",
            status="success",
        ),
        raw_response=raw_payload.get("raw_response") if include_raw else None,
    )


def normalize_leetcode_activity(raw_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize LeetCode submission calendar events and lifetime totals."""
    events: list[dict[str, Any]] = []
    snapshots: list[dict[str, Any]] = []

    for item in raw_items:
        matched = item.get("matchedUser") or {}
        username = str(matched.get("username", item.get("username", "")))
        start_date = str(item.get("start_date", "2026-01-01"))
        end_date = str(item.get("end_date", "2026-12-31"))
        target_year = int(start_date[:4])

        calendar_raw = (matched.get("userCalendar") or {}).get("submissionCalendar")
        if isinstance(calendar_raw, str) and calendar_raw.strip():
            try:
                cal = json.loads(calendar_raw)
            except json.JSONDecodeError:
                cal = {}
            for ts_str, count in cal.items():
                dt = datetime.fromtimestamp(int(ts_str), tz=UTC)
                date_str = dt.strftime("%Y-%m-%d")
                if not (start_date <= date_str <= end_date) or int(count) <= 0:
                    continue
                events.append(
                    NormalizedActivityEvent(
                        platform="leetcode",
                        event_type="problem_solved",
                        event_id=f"lc-cal-{username}-{date_str}",
                        occurred_at=f"{date_str}T12:00:00Z",
                        year=dt.year,
                        month=dt.month,
                        metadata={"submissions": int(count), "username": username},
                        source_url=f"https://leetcode.com/u/{username}/",
                        is_verified=True,
                    ).model_dump()
                )

        structured = build_leetcode_normalized_stats(item, include_raw=False)
        snapshots.append(
            NormalizedSnapshotMetric(
                platform="leetcode",
                period_key=datetime.now(UTC).strftime("%Y-%m"),
                year=target_year,
                kind=MetricKind.LIFETIME_TOTAL,
                metrics={
                    "total_solved": structured.lifetime_stats.total_solved,
                    "easy_solved": structured.lifetime_stats.easy_solved,
                    "medium_solved": structured.lifetime_stats.medium_solved,
                    "hard_solved": structured.lifetime_stats.hard_solved,
                    "contest_rating": structured.contest_stats.rating,
                    "contests_attended": structured.contest_stats.contests_attended,
                    "language_stats": [
                        lang.model_dump() for lang in structured.language_stats
                    ],
                },
            ).model_dump()
        )

    return {"events": events, "snapshots": snapshots}
