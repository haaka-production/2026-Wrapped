"""FastAPI dependencies for anonymous session validation, CSRF, and MongoDB."""

from typing import Any

from fastapi import Cookie, Depends, Header, HTTPException, Request, status
from pymongo.asynchronous.database import AsyncDatabase

from techrap.core.config import get_settings
from techrap.core.security import (
    ANON_SESSION_COOKIE_NAME,
    CSRF_COOKIE_NAME,
    constant_time_equals,
    hash_token,
)
from techrap.database.mongo import mongo_manager
from techrap.repositories.anonymous_session_repo import AnonymousSessionRepository


def get_db() -> AsyncDatabase:
    """Return the active MongoDB database instance."""
    return mongo_manager.get_database()


async def verify_csrf(
    request: Request,
    csrf_cookie: str | None = Cookie(default=None, alias=CSRF_COOKIE_NAME),
    csrf_header: str | None = Header(default=None, alias="X-CSRF-Token"),
) -> None:
    """Validate double-submit CSRF token on state-changing requests."""
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    if not csrf_cookie or not csrf_header:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Missing CSRF token.",
        )
    if not constant_time_equals(csrf_cookie, csrf_header):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid CSRF token.",
        )


async def get_current_session(
    db: AsyncDatabase = Depends(get_db),
    anon_token: str | None = Cookie(default=None, alias=ANON_SESSION_COOKIE_NAME),
) -> dict[str, Any]:
    """Authenticate caller via HTTP-only anonymous session cookie."""
    if not anon_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Anonymous session required.",
        )

    settings = get_settings()
    session_hash = hash_token(anon_token, settings.session_secret)
    repo = AnonymousSessionRepository(db)
    session = await repo.find_active_by_hash(session_hash)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Anonymous session expired or invalid.",
        )
    await repo.touch_last_active(session_hash)
    session["session_id"] = str(session["_id"])
    return session
