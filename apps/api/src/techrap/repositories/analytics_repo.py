"""Repository for normalized events, snapshots, and yearly analytics."""

from typing import Any

from pymongo.asynchronous.database import AsyncDatabase

from techrap.models.analytics import ManualImportDocument, YearlyAnalyticsDocument


class AnalyticsRepository:
    """Data access for `activity_events`, `metric_snapshots`, and `yearly_analytics`."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._events = db["activity_events"]
        self._snapshots = db["metric_snapshots"]
        self._yearly = db["yearly_analytics"]
        self._imports = db["manual_imports"]

    async def list_events_for_year(
        self, session_id: str, year: int
    ) -> list[dict[str, Any]]:
        """Fetch all normalized events for an anonymous session in a given year."""
        cursor = self._events.find({"session_id": session_id, "year": year})
        return [dict(doc) async for doc in cursor]

    async def list_snapshots_for_year(
        self, session_id: str, year: int
    ) -> list[dict[str, Any]]:
        """Fetch all metric snapshots for an anonymous session and year."""
        cursor = self._snapshots.find({"session_id": session_id, "year": year})
        return [dict(doc) async for doc in cursor]

    async def get_yearly_analytics(
        self, session_id: str, year: int
    ) -> dict[str, Any] | None:
        """Fetch persisted yearly analytics if present."""
        doc = await self._yearly.find_one({"session_id": session_id, "year": year})
        return dict(doc) if doc else None

    async def upsert_yearly_analytics(
        self, doc: YearlyAnalyticsDocument
    ) -> dict[str, Any]:
        """Persist or update computed yearly analytics."""
        payload = doc.model_dump()
        existing = await self._yearly.find_one(
            {"session_id": doc.session_id, "year": doc.year}
        )
        if existing:
            await self._yearly.update_one({"_id": existing["_id"]}, {"$set": payload})
            payload["_id"] = existing["_id"]
            return payload

        res = await self._yearly.insert_one(payload)
        payload["_id"] = res.inserted_id
        return payload

    async def create_manual_import(self, doc: ManualImportDocument) -> dict[str, Any]:
        """Persist a user-provided manual import."""
        payload = doc.model_dump()
        res = await self._imports.insert_one(payload)
        payload["_id"] = res.inserted_id
        return payload
