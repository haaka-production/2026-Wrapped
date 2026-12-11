"""Pydantic models for raw data, events, snapshots, sync jobs, and analytics."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from techrap.models import utc_now


class RawPlatformDataDocument(BaseModel):
    """Document schema for `raw_platform_data` collection."""

    session_id: str
    connection_id: str
    platform: str
    data_type: str
    period_start: str
    period_end: str
    payload: dict[str, Any]
    fetched_at: datetime = Field(default_factory=utc_now)
    schema_version: int = 1


class ActivityEventDocument(BaseModel):
    """Document schema for `activity_events` collection."""

    session_id: str
    platform: str
    event_type: str
    event_id: str
    occurred_at: datetime
    year: int
    month: int
    metadata: dict[str, Any] = Field(default_factory=dict)
    source_url: str | None = None
    is_verified: bool = True
    schema_version: int = 1


class MetricSnapshotDocument(BaseModel):
    """Document schema for `metric_snapshots` collection."""

    session_id: str
    platform: str
    year: int
    period: str = "yearly"
    period_key: str
    kind: str  # lifetime_total | yearly_delta | period_activity | captured_total
    metrics: dict[str, Any]
    captured_at: datetime = Field(default_factory=utc_now)
    schema_version: int = 1


class PlatformSyncJobDocument(BaseModel):
    """Document schema for `platform_sync_jobs` collection."""

    session_id: str
    connection_id: str
    platform: str
    year: int = 2026
    status: str = "queued"  # queued | running | succeeded | failed | dead_letter
    attempts: int = 0
    error_summary: str | None = None
    checkpoint: str | None = None
    requested_by: str = "user"  # user | scheduler
    created_at: datetime = Field(default_factory=utc_now)
    started_at: datetime | None = None
    finished_at: datetime | None = None
    next_run_at: datetime | None = None
    schema_version: int = 1


class YearlyAnalyticsDocument(BaseModel):
    """Document schema for `yearly_analytics` collection."""

    session_id: str
    year: int
    generated_at: datetime = Field(default_factory=utc_now)
    data_completeness: float = 0.0
    summary: dict[str, int | None]
    coverage: list[dict[str, Any]] = Field(default_factory=list)
    lifetime_stats: dict[str, Any] = Field(default_factory=dict)
    top_languages: list[dict[str, Any]] = Field(default_factory=list)
    top_platforms: list[dict[str, Any]] = Field(default_factory=list)
    monthly_activity: list[dict[str, Any]] = Field(default_factory=list)
    most_active_month: dict[str, Any] | None = None
    achievements: list[dict[str, Any]] = Field(default_factory=list)
    developer_personality: dict[str, Any]
    schema_version: int = 1


class ManualImportDocument(BaseModel):
    """Document schema for `manual_imports` collection."""

    session_id: str
    platform: str | None = None
    import_type: str
    payload: dict[str, Any]
    uploaded_at: datetime = Field(default_factory=utc_now)
    validation_status: str = "validated"
    is_user_provided: bool = True
    schema_version: int = 1
