"""GitHub integration schemas."""

from typing import Any

from pydantic import BaseModel, Field


class GitHubProfile(BaseModel):
    """Subset of GitHub user profile returned by REST/GraphQL."""

    id: int
    login: str
    name: str | None = None
    html_url: str
    public_repos: int = 0
    followers: int = 0


class GitHubRawActivity(BaseModel):
    """Raw GitHub activity bundle for a date range."""

    login: str
    start_date: str
    end_date: str
    contribution_days: list[dict[str, Any]] = Field(default_factory=list)
    repositories: list[dict[str, Any]] = Field(default_factory=list)
    pull_requests_count: int = 0
    issues_count: int = 0
