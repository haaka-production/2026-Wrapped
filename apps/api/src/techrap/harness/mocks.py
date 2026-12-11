"""Deterministic mock provider payloads for the TechRap 2026 test harness."""

import json
from contextlib import ExitStack
from datetime import UTC, datetime
from typing import Any
from unittest.mock import AsyncMock, patch


def _ts_2026(month: int, day: int) -> int:
    return int(datetime(2026, month, day, 12, 0, tzinfo=UTC).timestamp())


def install_harness_mocks(stack: ExitStack) -> None:
    """Attach mocked external provider clients for offline E2E harness runs."""
    # GitHub public REST mocks
    stack.enter_context(
        patch(
            "techrap.integrations.github.adapter.GitHubClient.get_user_by_username",
            new=AsyncMock(
                return_value={
                    "id": 1001,
                    "login": "ada-dev",
                    "html_url": "https://github.com/ada-dev",
                    "blog": "https://dev.to/ada",
                    "bio": "https://leetcode.com/u/ada_lc/",
                }
            ),
        )
    )
    stack.enter_context(
        patch(
            "techrap.integrations.github.adapter.GitHubClient.list_public_repos",
            new=AsyncMock(
                return_value=[
                    {
                        "name": "techrap-engine",
                        "html_url": "https://github.com/ada-dev/techrap-engine",
                        "stargazers_count": 64,
                        "created_at": "2026-03-15T10:00:00Z",
                        "language": "Python",
                    },
                    {
                        "name": "wrapped-ui",
                        "html_url": "https://github.com/ada-dev/wrapped-ui",
                        "stargazers_count": 29,
                        "created_at": "2026-05-02T10:00:00Z",
                        "language": "TypeScript",
                    },
                ]
            ),
        )
    )
    stack.enter_context(
        patch(
            "techrap.integrations.github.adapter.GitHubClient.list_public_events",
            new=AsyncMock(
                return_value=[
                    {
                        "id": "pub_ev_1",
                        "type": "PushEvent",
                        "created_at": "2026-10-09T12:00:00Z",
                        "repo": {"name": "ada-dev/techrap-engine"},
                        "payload": {"size": 12, "commits": [{} for _ in range(12)]},
                    }
                ]
            ),
        )
    )

    # LeetCode mock
    stack.enter_context(
        patch(
            "techrap.integrations.leetcode.adapter.LeetCodeClient.get_user_profile",
            new=AsyncMock(
                return_value={
                    "matchedUser": {
                        "username": "ada_lc",
                        "submitStatsGlobal": {
                            "acSubmissionNum": [
                                {"difficulty": "All", "count": 312},
                                {"difficulty": "Easy", "count": 120},
                                {"difficulty": "Medium", "count": 152},
                                {"difficulty": "Hard", "count": 40},
                            ]
                        },
                        "userCalendar": {
                            "submissionCalendar": json.dumps(
                                {
                                    str(_ts_2026(3, 10)): 4,
                                    str(_ts_2026(7, 22)): 6,
                                }
                            )
                        },
                    },
                    "userContestRanking": {
                        "rating": 1915.0,
                        "attendedContestsCount": 11,
                    },
                }
            ),
        )
    )

    # Codeforces mocks
    stack.enter_context(
        patch(
            "techrap.integrations.codeforces.adapter.CodeforcesClient.get_user_info",
            new=AsyncMock(
                return_value={"handle": "ada_cf", "rating": 1750, "maxRating": 1810}
            ),
        )
    )
    stack.enter_context(
        patch(
            "techrap.integrations.codeforces.adapter.CodeforcesClient.get_user_rating",
            new=AsyncMock(
                return_value=[
                    {
                        "contestId": 2050,
                        "contestName": "Codeforces Round 999",
                        "rank": 142,
                        "oldRating": 1680,
                        "newRating": 1750,
                        "ratingUpdateTimeSeconds": _ts_2026(8, 18),
                    }
                ]
            ),
        )
    )
    stack.enter_context(
        patch(
            "techrap.integrations.codeforces.adapter.CodeforcesClient.get_user_status",
            new=AsyncMock(
                return_value=[
                    {
                        "verdict": "OK",
                        "creationTimeSeconds": _ts_2026(8, 18),
                        "problem": {"contestId": 2050, "index": "A", "name": "Graph"},
                    }
                ]
            ),
        )
    )

    # Dev.to mock
    stack.enter_context(
        patch(
            "techrap.integrations.devto.adapter.DevToClient.get_articles",
            new=AsyncMock(
                return_value=[
                    {
                        "id": 9001,
                        "title": "Building TechRap 2026",
                        "published_at": "2026-11-01T10:00:00Z",
                        "positive_reactions_count": 88,
                        "url": "https://dev.to/ada/techrap-2026",
                    }
                ]
            ),
        )
    )

    # Hugging Face mock
    stack.enter_context(
        patch(
            "techrap.integrations.huggingface.adapter.HuggingFaceClient.get_author_items",
            new=AsyncMock(
                return_value=[
                    {"id": "ada/code-assistant", "createdAt": "2026-10-05T00:00:00Z"}
                ]
            ),
        )
    )


def build_harness_app() -> Any:
    """Create a FastAPI app wired to InMemoryDatabase for local harness runs."""
    from techrap.auth.dependencies import get_db
    from techrap.harness.memory_db import InMemoryDatabase
    from techrap.main import create_app

    db = InMemoryDatabase()
    harness_app = create_app()
    harness_app.dependency_overrides[get_db] = lambda: db
    return harness_app
