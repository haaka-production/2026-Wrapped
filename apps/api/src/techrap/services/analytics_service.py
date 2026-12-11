"""Analytics and manual import service."""

from typing import Any

from pymongo.asynchronous.database import AsyncDatabase

from techrap.analytics.engine import compute_yearly_analytics
from techrap.models.analytics import ManualImportDocument
from techrap.repositories.analytics_repo import AnalyticsRepository
from techrap.repositories.connection_repo import ConnectionRepository
from techrap.schemas.analytics import (
    ManualImportRequest,
    ManualImportResponse,
    MonthlyAnalyticsResponse,
    YearlyAnalyticsResponse,
)


def _yearly_doc_to_response(doc: dict[str, Any]) -> YearlyAnalyticsResponse:
    return YearlyAnalyticsResponse(
        year=int(doc["year"]),
        generated_at=doc["generated_at"],
        data_completeness=float(doc.get("data_completeness", 0.0)),
        summary=dict(doc["summary"]),
        coverage=list(doc.get("coverage") or []),
        lifetime_stats=dict(doc.get("lifetime_stats") or {}),
        top_languages=list(doc.get("top_languages") or []),
        top_platforms=list(doc.get("top_platforms") or []),
        monthly_activity=list(doc.get("monthly_activity") or []),
        most_active_month=doc.get("most_active_month"),
        achievements=list(doc.get("achievements") or []),
        developer_personality=dict(doc["developer_personality"]),
    )


class AnalyticsService:
    """Computes and retrieves annual developer analytics and manual imports."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._connections = ConnectionRepository(db)
        self._analytics = AnalyticsRepository(db)

    async def get_or_compute_yearly(
        self, session_id: str, year: int, *, recompute: bool = True
    ) -> YearlyAnalyticsResponse:
        """Return annual analytics, computing deterministically from current data."""
        if not recompute:
            existing = await self._analytics.get_yearly_analytics(session_id, year)
            if existing:
                return _yearly_doc_to_response(existing)

        connections = await self._connections.list_by_session(session_id)
        events = await self._analytics.list_events_for_year(session_id, year)
        snapshots = await self._analytics.list_snapshots_for_year(session_id, year)
        yearly_doc = compute_yearly_analytics(
            session_id=session_id,
            year=year,
            connections=connections,
            events=events,
            snapshots=snapshots,
        )
        saved = await self._analytics.upsert_yearly_analytics(yearly_doc)
        return _yearly_doc_to_response(saved)

    async def get_monthly_breakdown(
        self, session_id: str, year: int
    ) -> MonthlyAnalyticsResponse:
        """Return 12-month activity breakdown for a reporting year."""
        yearly = await self.get_or_compute_yearly(session_id, year)
        return MonthlyAnalyticsResponse(
            year=yearly.year,
            monthly_activity=yearly.monthly_activity,
            most_active_month=yearly.most_active_month,
        )

    async def record_manual_import(
        self, session_id: str, req: ManualImportRequest
    ) -> ManualImportResponse:
        """Store user-provided manual data explicitly marked unverified."""
        doc = ManualImportDocument(
            session_id=session_id,
            platform=req.platform.lower() if req.platform else None,
            import_type=req.import_type,
            payload=req.payload,
        )
        saved = await self._analytics.create_manual_import(doc)
        return ManualImportResponse(
            id=str(saved["_id"]),
            platform=saved.get("platform"),
            import_type=str(saved["import_type"]),
            is_user_provided=True,
            validation_status=str(saved["validation_status"]),
            uploaded_at=saved["uploaded_at"],
        )
