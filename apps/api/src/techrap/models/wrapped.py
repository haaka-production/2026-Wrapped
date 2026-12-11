"""Pydantic model for `wrapped_sessions` collection."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from techrap.models import utc_now


class WrappedSessionDocument(BaseModel):
    """Document schema for `wrapped_sessions` collection."""

    session_id: str
    year: int
    slug: str
    visibility: str = "private"  # private by default; public requires opt-in share
    share_token_hash: str | None = None
    share_expires_at: datetime | None = None
    share_revoked: bool = False
    status: str = "generated"
    story: list[dict[str, Any]]
    analytics_ref: str | None = None
    share_image_url: str | None = None
    generated_at: datetime = Field(default_factory=utc_now)
    schema_version: int = 1
