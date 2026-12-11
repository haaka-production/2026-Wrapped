"""LeetCode integration schemas."""

from typing import Any

from pydantic import BaseModel, Field


class LeetCodeStats(BaseModel):
    """Lifetime solved counts and contest stats from LeetCode public profile."""

    username: str
    total_solved: int = 0
    easy_solved: int = 0
    medium_solved: int = 0
    hard_solved: int = 0
    contest_rating: float | None = None


class LeetCodeLifetimeStats(BaseModel):
    """Lifetime problem-solving totals (never labelled as annual)."""

    total_solved: int | None = None
    easy_solved: int | None = None
    medium_solved: int | None = None
    hard_solved: int | None = None
    total_accepted_submissions: int | None = None


class LeetCodeLanguageStat(BaseModel):
    """Language-wise problem-solving stat preserving LeetCode's original name."""

    language: str
    count: int | None = None
    problems_solved: int | None = None
    accepted_submissions: int | None = None
    metric_type: str = "problems_solved"
    verified: bool = True


class LeetCodeContestStats(BaseModel):
    """LeetCode contest ranking stats (null when unranked/unavailable)."""

    rating: float | None = None
    contests_attended: int | None = None


class LeetCodeStatsMetadata(BaseModel):
    """Provenance and retrieval metadata."""

    fetched_at: str
    source: str = "leetcode_graphql"
    status: str = "success"


class LeetCodeNormalizedStats(BaseModel):
    """Normalized JSON output for LeetCode language-wise and lifetime statistics."""

    username: str
    platform: str = "leetcode"
    lifetime_stats: LeetCodeLifetimeStats
    language_stats: list[LeetCodeLanguageStat] = Field(default_factory=list)
    contest_stats: LeetCodeContestStats
    metadata: LeetCodeStatsMetadata
    raw_response: dict[str, Any] | None = None
