"""Wrapped story generation, retrieval, and random share-token routes."""

from datetime import timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Path, status
from pymongo.asynchronous.database import AsyncDatabase

from techrap.auth.dependencies import get_current_session, get_db, verify_csrf
from techrap.core.config import get_settings
from techrap.core.security import generate_token, hash_token
from techrap.models import utc_now
from techrap.models.wrapped import WrappedSessionDocument
from techrap.repositories.wrapped_repo import WrappedRepository
from techrap.schemas.wrapped import (
    WrappedSessionResponse,
    WrappedShareResponse,
    WrappedShareRevokeResponse,
    WrappedSlide,
    WrappedVisibilityUpdate,
)
from techrap.services.analytics_service import AnalyticsService
from techrap.wrapped.generator import generate_wrapped_story

router = APIRouter(prefix="/wrapped", tags=["wrapped"])
SHARE_TTL_DAYS = 90


def _doc_to_response(
    doc: dict[str, Any], data_completeness: float = 0.0
) -> WrappedSessionResponse:
    return WrappedSessionResponse(
        id=str(doc["_id"]),
        year=int(doc["year"]),
        slug=str(doc["slug"]),
        visibility=str(doc.get("visibility", "private")),
        status=str(doc.get("status", "generated")),
        story=[WrappedSlide(**s) for s in (doc.get("story") or [])],
        data_completeness=data_completeness,
        generated_at=doc["generated_at"],
    )


@router.post(
    "/{year}/generate",
    response_model=WrappedSessionResponse,
    dependencies=[Depends(verify_csrf)],
    summary="Generate or refresh annual TechRap Wrapped story",
)
async def generate_wrapped(
    year: int = Path(..., ge=2020, le=2030),
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> WrappedSessionResponse:
    """Compute analytics and generate a Wrapped story (private by default)."""
    session_id = str(session["session_id"])
    analytics = await AnalyticsService(db).get_or_compute_yearly(session_id, year)
    story = generate_wrapped_story(analytics=analytics)
    default_slug = f"techrap-{generate_token(8).lower()}-{year}"

    wrapped_doc = WrappedSessionDocument(
        session_id=session_id,
        year=year,
        slug=default_slug,
        visibility="private",
        story=story,
    )
    saved = await WrappedRepository(db).upsert_session(wrapped_doc)
    return _doc_to_response(saved, analytics.data_completeness)


@router.get(
    "/{year}",
    response_model=WrappedSessionResponse,
    summary="Get generated TechRap Wrapped story for a year",
)
async def get_wrapped(
    year: int = Path(..., ge=2020, le=2030),
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> WrappedSessionResponse:
    """Return the active anonymous session's Wrapped recap."""
    session_id = str(session["session_id"])
    doc = await WrappedRepository(db).find_by_session_and_year(session_id, year)
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wrapped recap not generated yet for this year.",
        )
    analytics = await AnalyticsService(db).get_or_compute_yearly(
        session_id, year, recompute=False
    )
    return _doc_to_response(doc, analytics.data_completeness)


@router.patch(
    "/{year}/visibility",
    response_model=WrappedSessionResponse,
    dependencies=[Depends(verify_csrf)],
    summary="Update public/private visibility of a Wrapped recap",
)
async def update_wrapped_visibility(
    payload: WrappedVisibilityUpdate,
    year: int = Path(..., ge=2020, le=2030),
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> WrappedSessionResponse:
    """Update public/private visibility for a Wrapped recap."""
    session_id = str(session["session_id"])
    updated = await WrappedRepository(db).update_visibility(
        session_id, year, payload.visibility
    )
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wrapped recap not found for this year.",
        )
    analytics = await AnalyticsService(db).get_or_compute_yearly(
        session_id, year, recompute=False
    )
    return _doc_to_response(updated, analytics.data_completeness)


@router.post(
    "/{year}/share",
    response_model=WrappedShareResponse,
    dependencies=[Depends(verify_csrf)],
    summary="Publish Wrapped recap via a random non-guessable share token",
)
async def create_wrapped_share(
    year: int = Path(..., ge=2020, le=2030),
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> WrappedShareResponse:
    """Generate a random share token and mark the Wrapped recap public."""
    session_id = str(session["session_id"])
    settings = get_settings()
    share_token = generate_token(32)
    token_hash = hash_token(share_token, settings.session_secret)
    expires_at = utc_now() + timedelta(days=SHARE_TTL_DAYS)

    updated = await WrappedRepository(db).set_share_token(
        session_id=session_id,
        year=year,
        share_token_hash=token_hash,
        share_expires_at=expires_at,
    )
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Generate your Wrapped recap before sharing.",
        )
    return WrappedShareResponse(
        year=year,
        share_token=share_token,
        share_url=f"{settings.frontend_url}/share/{share_token}",
        expires_at=expires_at,
    )


@router.delete(
    "/{year}/share",
    response_model=WrappedShareRevokeResponse,
    dependencies=[Depends(verify_csrf)],
    summary="Revoke public share token for a Wrapped recap",
)
async def revoke_wrapped_share(
    year: int = Path(..., ge=2020, le=2030),
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> WrappedShareRevokeResponse:
    """Revoke the active share token and return the recap to private."""
    session_id = str(session["session_id"])
    revoked = await WrappedRepository(db).revoke_share_token(session_id, year)
    if not revoked:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wrapped recap not found for this year.",
        )
    return WrappedShareRevokeResponse()
