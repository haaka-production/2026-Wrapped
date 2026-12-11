"""Codeforces integration schemas."""

from pydantic import BaseModel


class CodeforcesUser(BaseModel):
    """Codeforces user info summary."""

    handle: str
    rating: int | None = None
    max_rating: int | None = None
    rank: str | None = None
