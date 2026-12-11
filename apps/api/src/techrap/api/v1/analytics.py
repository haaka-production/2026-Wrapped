"""Developer analytics endpoints (anonymous-session scoped)."""

from typing import Any

from fastapi import APIRouter, Depends, Path
from pymongo.asynchronous.database import AsyncDatabase

from techrap.auth.dependencies import get_current_session, get_db
from techrap.schemas.analytics import (
    MonthlyAnalyticsResponse,
    YearlyAnalyticsResponse,
)
from techrap.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get(
    "/{year}",
    response_model=YearlyAnalyticsResponse,
    summary="Get aggregated annual developer analytics",
)
async def get_yearly_analytics(
    year: int = Path(..., ge=2020, le=2030),
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> YearlyAnalyticsResponse:
    """Return aggregated analytics with coverage and provenance for `{year}`."""
    service = AnalyticsService(db)
    return await service.get_or_compute_yearly(str(session["session_id"]), year)


@router.get(
    "/{year}/monthly",
    response_model=MonthlyAnalyticsResponse,
    summary="Get monthly activity breakdown",
)
async def get_monthly_analytics(
    year: int = Path(..., ge=2020, le=2030),
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> MonthlyAnalyticsResponse:
    """Return 12-month activity breakdown for `{year}`."""
    service = AnalyticsService(db)
    return await service.get_monthly_breakdown(str(session["session_id"]), year)
