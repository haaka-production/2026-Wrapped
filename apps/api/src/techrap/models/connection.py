"""Pydantic model for `platform_connections` (public profile references)."""

from datetime import datetime

from pydantic import BaseModel, Field

from techrap.models import utc_now


class PlatformConnectionDocument(BaseModel):
    """Document schema for public profile references in `platform_connections`."""

    session_id: str
    platform: str
    platform_user_id: str
    username: str
    profile_url: str | None = None
    auth_type: str = "public_profile"
    connection_status: str = "connected"
    scopes: list[str] = Field(default_factory=list)
    connected_at: datetime = Field(default_factory=utc_now)
    last_synced_at: datetime | None = None
    schema_version: int = 1
