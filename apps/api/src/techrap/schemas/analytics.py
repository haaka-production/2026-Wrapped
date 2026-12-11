"""API schemas for synchronization, analytics, and manual imports."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class SyncStartRequest(BaseModel):
    """Optional request body for POST /api/v1/sync/{connection_id}."""

    year: int = Field(default=2026, ge=2020, le=2030)
    run_inline: bool = Field(
        default=False,
        description="Execute sync immediately if worker queue is bypassed in dev.",
    )


class SyncJobResponse(BaseModel):
    """Synchronization job status response (no secrets)."""

    id: str
    connection_id: str
    platform: str
    year: int
    status: str
    attempts: int
    error_summary: str | None = None
    requested_by: str
    created_at: datetime
    started_at: datetime | None = None
    finished_at: datetime | None = None
    next_run_at: datetime | None = None


class YearlyAnalyticsResponse(BaseModel):
    """Aggregated annual developer analytics with honest coverage & provenance."""

    year: int
    generated_at: datetime
    data_completeness: float
    summary: dict[str, int | None]
    coverage: list[dict[str, Any]]
    lifetime_stats: dict[str, Any]
    top_languages: list[dict[str, Any]]
    top_platforms: list[dict[str, Any]]
    monthly_activity: list[dict[str, Any]]
    most_active_month: dict[str, Any] | None = None
    achievements: list[dict[str, Any]]
    developer_personality: dict[str, Any]


class MonthlyAnalyticsResponse(BaseModel):
    """Monthly breakdown response for GET /api/v1/analytics/{year}/monthly."""

    year: int
    monthly_activity: list[dict[str, Any]]
    most_active_month: dict[str, Any] | None = None


class ManualImportRequest(BaseModel):
    """Payload for POST /api/v1/imports."""

    platform: str | None = Field(default=None, max_length=32)
    import_type: str = Field(..., min_length=2, max_length=64)
    payload: dict[str, Any]


class ManualImportResponse(BaseModel):
    """Confirmation of manual import (explicitly labelled user-provided)."""

    id: str
    platform: str | None = None
    import_type: str
    is_user_provided: bool = True
    validation_status: str
    uploaded_at: datetime
