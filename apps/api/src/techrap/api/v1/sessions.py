"""Anonymous session management routes (no registration or PII)."""

from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Cookie, Depends, Response, status
from pymongo.asynchronous.database import AsyncDatabase

from techrap.auth.dependencies import get_current_session, get_db, verify_csrf
from techrap.core.config import get_settings
from techrap.core.security import (
    ANON_SESSION_COOKIE_NAME,
    ANON_SESSION_TTL_SECONDS,
    clear_anon_session_cookies,
    generate_token,
    hash_token,
    set_anon_session_cookies,
)
from techrap.models import utc_now
from techrap.models.session import AnonymousSessionDocument
from techrap.repositories.anonymous_session_repo import AnonymousSessionRepository
from techrap.schemas.session import (
    AnonymousSessionDeleteResponse,
    AnonymousSessionResponse,
)

router = APIRouter(prefix="/sessions", tags=["sessions"])


def _doc_to_response(doc: dict[str, Any]) -> AnonymousSessionResponse:
    return AnonymousSessionResponse(
        session_id=str(doc["_id"]),
        status=str(doc["status"]),
        created_at=doc["created_at"],
        expires_at=doc["expires_at"],
        last_active_at=doc["last_active_at"],
    )


@router.post(
    "/anonymous",
    response_model=AnonymousSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create or resume an anonymous TechRap session",
)
async def create_anonymous_session(
    response: Response,
    db: AsyncDatabase = Depends(get_db),
    existing_token: str | None = Cookie(default=None, alias=ANON_SESSION_COOKIE_NAME),
) -> AnonymousSessionResponse:
    """Create a temporary anonymous session (or resume if cookie is active)."""
    settings = get_settings()
    repo = AnonymousSessionRepository(db)

    if existing_token:
        existing_hash = hash_token(existing_token, settings.session_secret)
        active = await repo.find_active_by_hash(existing_hash)
        if active:
            await repo.touch_last_active(existing_hash)
            return _doc_to_response(active)

    session_token = generate_token(48)
    csrf_token = generate_token(32)
    now = utc_now()
    doc = AnonymousSessionDocument(
        session_hash=hash_token(session_token, settings.session_secret),
        status="active",
        created_at=now,
        expires_at=now + timedelta(seconds=ANON_SESSION_TTL_SECONDS),
        last_active_at=now,
    )
    saved = await repo.create(doc)
    set_anon_session_cookies(
        response,
        session_token=session_token,
        csrf_token=csrf_token,
        settings=settings,
    )
    return _doc_to_response(saved)


@router.get(
    "/current",
    response_model=AnonymousSessionResponse,
    summary="Get current anonymous session metadata",
)
async def get_current_anonymous_session(
    session: dict[str, Any] = Depends(get_current_session),
) -> AnonymousSessionResponse:
    """Return active anonymous session metadata."""
    return _doc_to_response(session)


@router.delete(
    "/current",
    response_model=AnonymousSessionDeleteResponse,
    dependencies=[Depends(verify_csrf)],
    summary="Revoke current anonymous session",
)
async def delete_current_anonymous_session(
    response: Response,
    db: AsyncDatabase = Depends(get_db),
    anon_token: str | None = Cookie(default=None, alias=ANON_SESSION_COOKIE_NAME),
    _session: dict[str, Any] = Depends(get_current_session),
) -> AnonymousSessionDeleteResponse:
    """Revoke the active anonymous session and clear cookies."""
    settings = get_settings()
    if anon_token:
        session_hash = hash_token(anon_token, settings.session_secret)
        await AnonymousSessionRepository(db).revoke_by_hash(session_hash)
    clear_anon_session_cookies(response, settings)
    return AnonymousSessionDeleteResponse()
