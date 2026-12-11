"""Repository for sync jobs, raw payloads, deduplicated events, and snapshots."""

from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from techrap.models import utc_now
from techrap.models.analytics import (
    ActivityEventDocument,
    MetricSnapshotDocument,
    PlatformSyncJobDocument,
    RawPlatformDataDocument,
)


class SyncRepository:
    """Data access for synchronization jobs and normalized platform records."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._db = db
        self._jobs = db["platform_sync_jobs"]
        self._raw = db["raw_platform_data"]
        self._events = db["activity_events"]
        self._snapshots = db["metric_snapshots"]
        self._connections = db["platform_connections"]

    async def create_job(self, job: PlatformSyncJobDocument) -> dict[str, Any]:
        """Insert a new sync job."""
        payload = job.model_dump()
        res = await self._jobs.insert_one(payload)
        payload["_id"] = res.inserted_id
        return payload

    async def find_job(
        self, job_id: str, session_id: str | None = None
    ) -> dict[str, Any] | None:
        """Find a sync job by ID (optionally scoped to session_id)."""
        if not ObjectId.is_valid(job_id):
            return None
        query: dict[str, Any] = {"_id": ObjectId(job_id)}
        if session_id is not None:
            query["session_id"] = session_id
        doc = await self._jobs.find_one(query)
        return dict(doc) if doc else None

    async def update_job(self, job_id: str, updates: dict[str, Any]) -> None:
        """Update sync job status and timestamps."""
        if not ObjectId.is_valid(job_id):
            return
        await self._jobs.update_one({"_id": ObjectId(job_id)}, {"$set": updates})

    async def save_raw_payload(self, raw_doc: RawPlatformDataDocument) -> None:
        """Persist raw platform payload."""
        await self._raw.insert_one(raw_doc.model_dump())

    async def upsert_events(self, events: list[ActivityEventDocument]) -> int:
        """Idempotently upsert normalized events deduplicated by event_id."""
        inserted_or_updated = 0
        for event in events:
            payload = event.model_dump()
            existing = await self._events.find_one(
                {
                    "session_id": event.session_id,
                    "platform": event.platform,
                    "event_id": event.event_id,
                }
            )
            if existing:
                await self._events.update_one(
                    {"_id": existing["_id"]}, {"$set": payload}
                )
            else:
                try:
                    await self._events.insert_one(payload)
                except DuplicateKeyError:
                    await self._events.update_one(
                        {
                            "session_id": event.session_id,
                            "platform": event.platform,
                            "event_id": event.event_id,
                        },
                        {"$set": payload},
                    )
            inserted_or_updated += 1
        return inserted_or_updated

    async def upsert_snapshot(self, snapshot: MetricSnapshotDocument) -> None:
        """Idempotently store a metric snapshot for a period key and kind."""
        payload = snapshot.model_dump()
        existing = await self._snapshots.find_one(
            {
                "session_id": snapshot.session_id,
                "platform": snapshot.platform,
                "period_key": snapshot.period_key,
                "kind": snapshot.kind,
            }
        )
        if existing:
            await self._snapshots.update_one(
                {"_id": existing["_id"]}, {"$set": payload}
            )
        else:
            await self._snapshots.insert_one(payload)

    async def mark_connection_synced(
        self, connection_id: str, synced_at: datetime | None = None
    ) -> None:
        """Update `last_synced_at` on the platform profile reference."""
        if not ObjectId.is_valid(connection_id):
            return
        await self._connections.update_one(
            {"_id": ObjectId(connection_id)},
            {"$set": {"last_synced_at": synced_at or utc_now()}},
        )
