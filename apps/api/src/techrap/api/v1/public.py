"""Public Wrapped recap retrieval endpoint via random share token."""

from fastapi import APIRouter, Depends, HTTPException, Path, status
from pymongo.asynchronous.database import AsyncDatabase

from techrap.auth.dependencies import get_db
from techrap.core.config import get_settings
from techrap.core.security import hash_token
from techrap.repositories.wrapped_repo import WrappedRepository
from techrap.schemas.wrapped import PublicWrappedResponse, WrappedSlide
from techrap.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/public", tags=["public"])


@router.get(
    "/{share_token}",
    response_model=PublicWrappedResponse,
    summary="Get public Wrapped recap by random share token",
)
async def get_public_wrapped_by_token(
    share_token: str = Path(..., min_length=16, max_length=128),
    db: AsyncDatabase = Depends(get_db),
) -> PublicWrappedResponse:
    """Return a published Wrapped recap for a valid, non-revoked share token."""
    settings = get_settings()
    token_hash = hash_token(share_token, settings.session_secret)
    wrapped = await WrappedRepository(db).find_by_share_token_hash(token_hash)
    if not wrapped:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Public Wrapped recap not found or link has been revoked.",
        )

    session_id = str(wrapped["session_id"])
    year = int(wrapped["year"])
    analytics = await AnalyticsService(db).get_or_compute_yearly(
        session_id, year, recompute=False
    )
    return PublicWrappedResponse(
        year=year,
        slug=str(wrapped["slug"]),
        story=[WrappedSlide(**s) for s in (wrapped.get("story") or [])],
        data_completeness=analytics.data_completeness,
        generated_at=wrapped["generated_at"],
    )
