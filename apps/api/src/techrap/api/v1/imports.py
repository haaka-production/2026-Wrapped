"""Manual data import endpoints (user-provided, never marked verified)."""

from typing import Any

from fastapi import APIRouter, Depends, status
from pymongo.asynchronous.database import AsyncDatabase

from techrap.auth.dependencies import get_current_session, get_db, verify_csrf
from techrap.schemas.analytics import ManualImportRequest, ManualImportResponse
from techrap.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/imports", tags=["imports"])


@router.post(
    "",
    response_model=ManualImportResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
    summary="Upload manual developer data (labelled user-provided)",
)
async def create_manual_import(
    payload: ManualImportRequest,
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> ManualImportResponse:
    """Store user-provided manual data without marking it as verified."""
    service = AnalyticsService(db)
    return await service.record_manual_import(str(session["session_id"]), payload)
