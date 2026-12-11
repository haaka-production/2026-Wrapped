"""API schemas for public platform profile references."""

from datetime import datetime

from pydantic import BaseModel, Field


class ProfileLinkRequest(BaseModel):
    """Payload for linking a public developer profile (no OAuth or passwords)."""

    platform: str = Field(..., min_length=2, max_length=32)
    username: str | None = Field(default=None, max_length=120)
    profile_url: str | None = Field(default=None, max_length=500)


class ProfileLinkResponse(BaseModel):
    """Safe representation of a linked public profile."""

    id: str
    platform: str
    platform_user_id: str
    username: str
    profile_url: str | None = None
    auth_type: str
    connection_status: str
    connected_at: datetime
    last_synced_at: datetime | None = None


class ProfileDeleteResponse(BaseModel):
    """Confirmation of public profile removal."""

    status: str = "disconnected"
