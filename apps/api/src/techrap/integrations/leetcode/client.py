"""Async HTTP client for LeetCode public GraphQL profile endpoint."""

import asyncio
from typing import Any

import httpx

LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"

PROFILE_QUERY = """
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    username
    languageProblemCount {
      languageName
      problemsSolved
    }
    submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
        submissions
      }
    }
    badges {
      id
      displayName
    }
    userCalendar {
      submissionCalendar
    }
  }
  userContestRanking(username: $username) {
    rating
    attendedContestsCount
  }
  userProfileUserQuestionProgressV2(userSlug: $username) {
    numAcceptedQuestions {
      count
      difficulty
    }
  }
}
"""


class LeetCodeClientError(Exception):
    """Raised when LeetCode public GraphQL request fails."""


class LeetCodeClient:
    """Fetches public LeetCode profile, language stats, and submission calendar."""

    def __init__(self, *, timeout_seconds: float = 15.0, max_retries: int = 2) -> None:
        self._timeout = timeout_seconds
        self._max_retries = max_retries

    async def get_user_profile(self, username: str) -> dict[str, Any]:
        """Query public LeetCode profile with retries, timeouts, and raw capture."""
        clean_username = username.strip()
        if not clean_username:
            raise LeetCodeClientError("LeetCode username is required.")

        last_exc: Exception | None = None
        resp: httpx.Response | None = None

        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self._timeout) as client:
                    resp = await client.post(
                        LEETCODE_GRAPHQL_URL,
                        json={
                            "query": PROFILE_QUERY,
                            "variables": {"username": clean_username},
                        },
                        headers={
                            "Content-Type": "application/json",
                            "User-Agent": "TechRap-2026",
                        },
                    )
                if resp.status_code in {429, 500, 502, 503, 504}:
                    if attempt < self._max_retries:
                        await asyncio.sleep(0.5 * (2**attempt))
                        continue
                break
            except httpx.HTTPError as exc:
                last_exc = exc
                if attempt < self._max_retries:
                    await asyncio.sleep(0.5 * (2**attempt))
                    continue
                raise LeetCodeClientError(
                    f"LeetCode network error: {exc}"
                ) from exc

        if resp is None:
            raise LeetCodeClientError(f"LeetCode request failed: {last_exc}")

        if resp.status_code >= 400:
            raise LeetCodeClientError(f"LeetCode API error: {resp.status_code}")

        payload = dict(resp.json())
        data = payload.get("data") or {}
        matched = data.get("matchedUser")
        if not matched:
            raise LeetCodeClientError(f"LeetCode user '{clean_username}' not found.")

        return {
            "matchedUser": matched,
            "userContestRanking": data.get("userContestRanking"),
            "userProfileUserQuestionProgressV2": data.get(
                "userProfileUserQuestionProgressV2"
            ),
            "raw_response": payload,
        }
