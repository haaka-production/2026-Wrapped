"""Public developer profile linking endpoints (session-scoped, no OAuth)."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from techrap.auth.dependencies import get_current_session, get_db, verify_csrf
from techrap.core.config import get_settings
from techrap.core.ssrf import SSRFError
from techrap.schemas.connection import (
    ProfileDeleteResponse,
    ProfileLinkRequest,
    ProfileLinkResponse,
)
from techrap.services.connection_service import ConnectionService

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get(
    "",
    response_model=list[ProfileLinkResponse],
    summary="List public developer profiles linked to current anonymous session",
)
async def list_profiles(
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> list[ProfileLinkResponse]:
    """Return all public profile links for the active anonymous session."""
    service = ConnectionService(db, get_settings())
    return await service.list_profiles(str(session["session_id"]))


@router.post(
    "",
    response_model=ProfileLinkResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
    summary="Link a public developer profile by username or profile URL",
)
async def add_profile(
    payload: ProfileLinkRequest,
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> ProfileLinkResponse:
    """Validate and link a public developer profile to the anonymous session."""
    service = ConnectionService(db, get_settings())
    try:
        return await service.link_profile(str(session["session_id"]), payload)
    except (ValueError, SSRFError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        ) from exc


@router.delete(
    "/{profile_id}",
    response_model=ProfileDeleteResponse,
    dependencies=[Depends(verify_csrf)],
    summary="Remove a linked public profile and its cached session data",
)
async def remove_profile(
    profile_id: str,
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> ProfileDeleteResponse:
    """Delete a public profile reference and its associated session data."""
    service = ConnectionService(db, get_settings())
    deleted = await service.remove_profile(str(session["session_id"]), profile_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile link not found.",
        )
    return ProfileDeleteResponse()
