"""Pydantic document model for `anonymous_sessions` collection."""

from datetime import datetime

from pydantic import BaseModel, Field

from techrap.models import utc_now


class AnonymousSessionDocument(BaseModel):
    """Document schema for temporary anonymous sessions (no PII)."""

    session_hash: str
    status: str = "active"  # active | revoked
    created_at: datetime = Field(default_factory=utc_now)
    expires_at: datetime
    last_active_at: datetime = Field(default_factory=utc_now)
    schema_version: int = 1
