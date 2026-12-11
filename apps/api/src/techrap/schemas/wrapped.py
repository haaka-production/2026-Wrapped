"""API schemas for Wrapped story generation and random-token public sharing."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel


class WrappedSlide(BaseModel):
    """Single slide in a TechRap Wrapped story."""

    id: str
    type: str
    title: str
    subtitle: str | None = None
    available: bool = True
    data: dict[str, Any]


class WrappedSessionResponse(BaseModel):
    """Session-scoped Wrapped recap response."""

    id: str
    year: int
    slug: str
    visibility: str
    status: str
    story: list[WrappedSlide]
    data_completeness: float
    generated_at: datetime


class WrappedVisibilityUpdate(BaseModel):
    """Payload for PATCH /api/v1/wrapped/{year}/visibility."""

    visibility: Literal["public", "private"]


class WrappedShareResponse(BaseModel):
    """Response when publishing a Wrapped recap via a random share token."""

    year: int
    share_token: str
    share_url: str
    expires_at: datetime


class WrappedShareRevokeResponse(BaseModel):
    """Confirmation of share-token revocation."""

    status: str = "revoked"


class PublicWrappedResponse(BaseModel):
    """Publicly shareable Wrapped recap (no session IDs, emails, or raw payloads)."""

    year: int
    slug: str
    story: list[WrappedSlide]
    data_completeness: float
    generated_at: datetime
