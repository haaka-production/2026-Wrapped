"""Session, token hashing, and cookie security utilities."""

import hashlib
import hmac
import secrets
from typing import Literal

from fastapi import Response

from techrap.core.config import Settings

ANON_SESSION_COOKIE_NAME = "techrap_anon_session"
CSRF_COOKIE_NAME = "techrap_csrf"

ANON_SESSION_TTL_SECONDS = 60 * 60 * 24 * 7  # 7 days


def generate_token(nbytes: int = 32) -> str:
    """Generate a cryptographically secure URL-safe token."""
    return secrets.token_urlsafe(nbytes)


def hash_token(token: str, secret: str) -> str:
    """Compute an HMAC-SHA256 hex digest for storing session/share tokens."""
    return hmac.new(
        secret.encode("utf-8"),
        token.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def constant_time_equals(a: str, b: str) -> bool:
    """Compare two strings in constant time."""
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def set_anon_session_cookies(
    response: Response,
    *,
    session_token: str,
    csrf_token: str,
    settings: Settings,
) -> None:
    """Attach HTTP-only anonymous session cookie and readable CSRF cookie."""
    is_prod = settings.app_env == "production"
    samesite: Literal["lax", "strict", "none"] = "lax"

    response.set_cookie(
        key=ANON_SESSION_COOKIE_NAME,
        value=session_token,
        max_age=ANON_SESSION_TTL_SECONDS,
        httponly=True,
        secure=is_prod,
        samesite=samesite,
        path="/",
    )
    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=csrf_token,
        max_age=ANON_SESSION_TTL_SECONDS,
        httponly=False,
        secure=is_prod,
        samesite=samesite,
        path="/",
    )


def clear_anon_session_cookies(response: Response, settings: Settings) -> None:
    """Clear anonymous session and CSRF cookies."""
    is_prod = settings.app_env == "production"
    response.delete_cookie(
        key=ANON_SESSION_COOKIE_NAME,
        path="/",
        secure=is_prod,
        samesite="lax",
    )
    response.delete_cookie(
        key=CSRF_COOKIE_NAME,
        path="/",
        secure=is_prod,
        samesite="lax",
    )
