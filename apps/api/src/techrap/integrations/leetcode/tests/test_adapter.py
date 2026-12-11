"""Unit tests for LeetCode adapter, language stats, and normalizer."""

import json
from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

from techrap.integrations.leetcode.adapter import LeetCodeAdapter
from techrap.integrations.leetcode.service import collect_leetcode_stats


async def test_leetcode_connect_and_lifetime_kind() -> None:
    """LeetCodeAdapter tags solved totals as lifetime_total and includes languages."""
    ts_2026 = int(datetime(2026, 6, 15, 12, 0, tzinfo=UTC).timestamp())
    mock_payload = {
        "matchedUser": {
            "username": "lc_dev",
            "languageProblemCount": [
                {"languageName": "Python3", "problemsSolved": 48},
                {"languageName": "Java", "problemsSolved": 9},
                {"languageName": "Python", "problemsSolved": 8},
            ],
            "submitStatsGlobal": {
                "acSubmissionNum": [
                    {"difficulty": "All", "count": 66, "submissions": 83},
                    {"difficulty": "Easy", "count": 39, "submissions": 43},
                    {"difficulty": "Medium", "count": 22, "submissions": 25},
                    {"difficulty": "Hard", "count": 5, "submissions": 15},
                ]
            },
            "userCalendar": {
                "submissionCalendar": json.dumps({str(ts_2026): 3}),
            },
        },
        "userContestRanking": None,
        "raw_response": {"data": {"matchedUser": {"username": "lc_dev"}}},
    }

    adapter = LeetCodeAdapter()
    with patch(
        "techrap.integrations.leetcode.adapter.LeetCodeClient.get_user_profile",
        new=AsyncMock(return_value=mock_payload),
    ):
        meta = await adapter.connect({"username": "lc_dev"})
        raw = await adapter.fetch_activity("2026-01-01", "2026-12-31")

    assert meta["username"] == "lc_dev"
    normalized = await adapter.normalize(raw)
    assert len(normalized["events"]) == 1
    assert normalized["events"][0]["year"] == 2026
    snap = normalized["snapshots"][0]
    assert snap["kind"] == "lifetime_total"
    assert snap["metrics"]["total_solved"] == 66
    assert snap["metrics"]["contest_rating"] is None
    assert len(snap["metrics"]["language_stats"]) == 3


async def test_collect_leetcode_stats_preserves_languages_and_nulls() -> None:
    """Keep Python & Python3 separate and null missing contest fields."""
    mock_payload = {
        "matchedUser": {
            "username": "ajay_chakii",
            "languageProblemCount": [
                {"languageName": "Java", "problemsSolved": 9},
                {"languageName": "Python", "problemsSolved": 8},
                {"languageName": "Python3", "problemsSolved": 48},
            ],
            "submitStatsGlobal": {
                "acSubmissionNum": [
                    {"difficulty": "All", "count": 66, "submissions": 83},
                    {"difficulty": "Easy", "count": 39, "submissions": 43},
                    {"difficulty": "Medium", "count": 22, "submissions": 25},
                    {"difficulty": "Hard", "count": 5, "submissions": 15},
                ]
            },
        },
        "userContestRanking": None,
        "raw_response": {"data": {"matchedUser": {"username": "ajay_chakii"}}},
    }

    with patch(
        "techrap.integrations.leetcode.client.LeetCodeClient.get_user_profile",
        new=AsyncMock(return_value=mock_payload),
    ):
        result = await collect_leetcode_stats("ajay_chakii")

    assert result.username == "ajay_chakii"
    assert result.lifetime_stats.total_solved == 66
    # Must NOT sum languages (48 + 9 + 8 = 65 != 66) or merge Python + Python3
    langs = {entry.language: entry for entry in result.language_stats}
    assert set(langs.keys()) == {"Python3", "Java", "Python"}
    assert langs["Python3"].count == 48
    assert langs["Python"].count == 8
    assert langs["Python3"].accepted_submissions is None
    assert langs["Python3"].metric_type == "problems_solved"
    assert result.contest_stats.rating is None
    assert result.contest_stats.contests_attended is None
    assert result.raw_response is not None
