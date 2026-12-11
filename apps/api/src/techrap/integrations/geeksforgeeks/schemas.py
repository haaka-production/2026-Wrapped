"""GeeksforGeeks integration schemas."""

from pydantic import BaseModel


class GeeksForGeeksProfile(BaseModel):
    """User-linked or manually provided GeeksforGeeks statistics."""

    username: str
    problems_solved_lifetime: int | None = None
    coding_score: int | None = None
    is_user_provided: bool = True
