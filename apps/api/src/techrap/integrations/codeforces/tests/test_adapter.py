"""Unit tests for Codeforces adapter and normalizer."""

from datetime import UTC, datetime
from unittest.mock import AsyncMock, patch

from techrap.integrations.codeforces.adapter import CodeforcesAdapter


async def test_codeforces_connect_and_deduplicate_problems() -> None:
    """CodeforcesAdapter deduplicates accepted problems and records contests."""
    ts_2026 = int(datetime(2026, 5, 20, 14, 0, tzinfo=UTC).timestamp())
    adapter = CodeforcesAdapter()

    with (
        patch(
            "techrap.integrations.codeforces.adapter.CodeforcesClient.get_user_info",
            new=AsyncMock(
                return_value={"handle": "tourist", "rating": 3500, "maxRating": 3800}
            ),
        ),
        patch(
            "techrap.integrations.codeforces.adapter.CodeforcesClient.get_user_rating",
            new=AsyncMock(
                return_value=[
                    {
                        "contestId": 2000,
                        "contestName": "Round 2000",
                        "rank": 1,
                        "oldRating": 3450,
                        "newRating": 3500,
                        "ratingUpdateTimeSeconds": ts_2026,
                    }
                ]
            ),
        ),
        patch(
            "techrap.integrations.codeforces.adapter.CodeforcesClient.get_user_status",
            new=AsyncMock(
                return_value=[
                    {
                        "verdict": "OK",
                        "creationTimeSeconds": ts_2026,
                        "problem": {"contestId": 2000, "index": "A", "name": "Sum"},
                    },
                    {
                        "verdict": "OK",
                        "creationTimeSeconds": ts_2026 + 60,
                        "problem": {"contestId": 2000, "index": "A", "name": "Sum"},
                    },
                ]
            ),
        ),
    ):
        meta = await adapter.connect({"username": "tourist"})
        raw = await adapter.fetch_activity("2026-01-01", "2026-12-31")

    assert meta["username"] == "tourist"
    normalized = await adapter.normalize(raw)
    # 1 deduplicated problem + 1 contest
    assert len(normalized["events"]) == 2
    assert normalized["snapshots"][0]["metrics"]["problems_solved_in_period"] == 1
