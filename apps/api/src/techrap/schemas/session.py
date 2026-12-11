"""API schemas for anonymous sessions."""

from datetime import datetime

from pydantic import BaseModel


class AnonymousSessionResponse(BaseModel):
    """Public metadata for an active anonymous TechRap session (no secrets/PII)."""

    session_id: str
    status: str
    created_at: datetime
    expires_at: datetime
    last_active_at: datetime


class AnonymousSessionDeleteResponse(BaseModel):
    """Confirmation of anonymous session revocation."""

    status: str = "revoked"
