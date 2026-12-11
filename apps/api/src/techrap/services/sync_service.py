"""Synchronization service routing public fetches through TechRap MCP."""

import logging
from datetime import datetime, timedelta
from typing import Any

from pymongo.asynchronous.database import AsyncDatabase

from techrap.analytics.engine import compute_yearly_analytics
from techrap.core.config import Settings
from techrap.mcp.schemas import MCPToolStatus
from techrap.models import utc_now
from techrap.models.analytics import (
    ActivityEventDocument,
    MetricSnapshotDocument,
    PlatformSyncJobDocument,
    RawPlatformDataDocument,
)
from techrap.repositories.analytics_repo import AnalyticsRepository
from techrap.repositories.connection_repo import ConnectionRepository
from techrap.repositories.sync_repo import SyncRepository
from techrap.schemas.analytics import SyncJobResponse
from techrap.services.discovery_service import get_mcp_client

logger = logging.getLogger(__name__)
MAX_SYNC_ATTEMPTS = 3


def sync_job_to_response(doc: dict[str, Any]) -> SyncJobResponse:
    """Convert a sync job MongoDB document to a safe SyncJobResponse."""
    return SyncJobResponse(
        id=str(doc["_id"]),
        connection_id=str(doc["connection_id"]),
        platform=str(doc["platform"]),
        year=int(doc.get("year", 2026)),
        status=str(doc["status"]),
        attempts=int(doc.get("attempts", 0)),
        error_summary=doc.get("error_summary"),
        requested_by=str(doc.get("requested_by", "user")),
        created_at=doc["created_at"],
        started_at=doc.get("started_at"),
        finished_at=doc.get("finished_at"),
        next_run_at=doc.get("next_run_at"),
    )


class SyncService:
    """Orchestrates public platform sync jobs via MCP and analytics recomputation."""

    def __init__(self, db: AsyncDatabase, settings: Settings) -> None:
        self._db = db
        self._settings = settings
        self._connections = ConnectionRepository(db)
        self._sync = SyncRepository(db)
        self._analytics = AnalyticsRepository(db)

    async def enqueue_sync(
        self,
        *,
        session_id: str,
        connection_id: str,
        year: int = 2026,
        requested_by: str = "user",
        run_inline: bool = False,
    ) -> SyncJobResponse:
        """Create a queued sync job and dispatch to Celery (or run inline)."""
        conn = await self._connections.find_by_id_and_session(connection_id, session_id)
        if not conn:
            raise KeyError("Profile reference not found.")

        job = PlatformSyncJobDocument(
            session_id=session_id,
            connection_id=connection_id,
            platform=str(conn["platform"]),
            year=year,
            status="queued",
            requested_by=requested_by,
        )
        created = await self._sync.create_job(job)
        job_id = str(created["_id"])

        if run_inline:
            await self.run_sync_job(job_id)
            updated = await self._sync.find_job(job_id, session_id)
            return sync_job_to_response(updated or created)

        try:
            from techrap.workers.sync_tasks import sync_connection_task

            sync_connection_task.delay(job_id)
        except Exception:
            logger.warning(
                "Celery broker unavailable for job %s; job remains queued.",
                job_id,
            )

        return sync_job_to_response(created)

    async def enqueue_all_for_session(
        self,
        *,
        session_id: str,
        year: int = 2026,
        run_inline: bool = False,
    ) -> list[SyncJobResponse]:
        """Enqueue sync jobs for all public profiles in an anonymous session."""
        connections = await self._connections.list_by_session(session_id)
        jobs: list[SyncJobResponse] = []
        for conn in connections:
            job = await self.enqueue_sync(
                session_id=session_id,
                connection_id=str(conn["_id"]),
                year=year,
                run_inline=run_inline,
            )
            jobs.append(job)
        return jobs

    async def get_job_status(
        self, session_id: str, job_id: str
    ) -> SyncJobResponse | None:
        """Return job status if owned by anonymous session."""
        doc = await self._sync.find_job(job_id, session_id)
        return sync_job_to_response(doc) if doc else None

    async def run_sync_job(self, job_id: str) -> None:
        """Execute a sync job via TechRap MCP with backoff & dead-letter."""
        job = await self._sync.find_job(job_id)
        if not job:
            return

        session_id = str(job["session_id"])
        connection_id = str(job["connection_id"])
        year = int(job.get("year", 2026))
        attempts = int(job.get("attempts", 0)) + 1

        await self._sync.update_job(
            job_id,
            {
                "status": "running",
                "attempts": attempts,
                "started_at": utc_now(),
                "error_summary": None,
            },
        )

        conn = await self._connections.find_by_id_and_session(connection_id, session_id)
        if not conn:
            await self._sync.update_job(
                job_id,
                {
                    "status": "dead_letter",
                    "error_summary": "Profile reference no longer exists.",
                    "finished_at": utc_now(),
                },
            )
            return

        platform = str(conn["platform"])
        target = str(conn.get("profile_url") or conn.get("username") or "")
        start_date = f"{year}-01-01"
        end_date = f"{year}-12-31"

        try:
            mcp_client = get_mcp_client(self._settings)
            mcp_res = await mcp_client.fetch_public_activity(
                platform, target, year=year
            )

            if mcp_res.status in {
                MCPToolStatus.NOT_FOUND,
                MCPToolStatus.INVALID_INPUT,
            }:
                await self._sync.update_job(
                    job_id,
                    {
                        "status": "dead_letter",
                        "error_summary": mcp_res.error_message
                        or f"Profile not found on {platform}.",
                        "finished_at": utc_now(),
                    },
                )
                return

            if mcp_res.status in {
                MCPToolStatus.RATE_LIMITED,
                MCPToolStatus.UNAVAILABLE,
                MCPToolStatus.ERROR,
            }:
                raise RuntimeError(
                    mcp_res.error_message
                    or f"MCP returned {mcp_res.status.value} for {platform}."
                )

            await self._sync.save_raw_payload(
                RawPlatformDataDocument(
                    session_id=session_id,
                    connection_id=connection_id,
                    platform=platform,
                    data_type="mcp_public_sync",
                    period_start=start_date,
                    period_end=end_date,
                    payload=mcp_res.model_dump(),
                )
            )

            events = [
                ActivityEventDocument(
                    session_id=session_id,
                    platform=str(ev["platform"]),
                    event_type=str(ev["event_type"]),
                    event_id=str(ev["event_id"]),
                    occurred_at=datetime.fromisoformat(
                        str(ev["occurred_at"]).replace("Z", "+00:00")
                    ),
                    year=int(ev["year"]),
                    month=int(ev["month"]),
                    metadata=dict(ev.get("metadata") or {}),
                    source_url=ev.get("source_url"),
                    is_verified=bool(ev.get("is_verified", True)),
                )
                for ev in mcp_res.data.get("events", [])
            ]
            await self._sync.upsert_events(events)

            for snap in mcp_res.data.get("snapshots", []):
                await self._sync.upsert_snapshot(
                    MetricSnapshotDocument(
                        session_id=session_id,
                        platform=str(snap["platform"]),
                        year=int(snap["year"]),
                        period_key=str(snap["period_key"]),
                        kind=str(snap["kind"]),
                        metrics=dict(snap.get("metrics") or {}),
                    )
                )

            now = utc_now()
            await self._sync.mark_connection_synced(connection_id, now)
            await self._recompute_analytics(session_id, year)

            await self._sync.update_job(
                job_id,
                {
                    "status": "succeeded",
                    "finished_at": now,
                    "error_summary": None,
                },
            )
        except Exception as exc:
            err_msg = f"{type(exc).__name__}: {str(exc)[:200]}"
            is_dead = attempts >= MAX_SYNC_ATTEMPTS
            backoff_seconds = 60 * (2 ** (attempts - 1))
            await self._sync.update_job(
                job_id,
                {
                    "status": "dead_letter" if is_dead else "failed",
                    "error_summary": err_msg,
                    "finished_at": utc_now() if is_dead else None,
                    "next_run_at": (
                        None
                        if is_dead
                        else utc_now() + timedelta(seconds=backoff_seconds)
                    ),
                },
            )

    async def _recompute_analytics(self, session_id: str, year: int) -> None:
        """Recompute and persist `yearly_analytics` for the session and year."""
        connections = await self._connections.list_by_session(session_id)
        events = await self._analytics.list_events_for_year(session_id, year)
        snapshots = await self._analytics.list_snapshots_for_year(session_id, year)
        yearly = compute_yearly_analytics(
            session_id=session_id,
            year=year,
            connections=connections,
            events=events,
            snapshots=snapshots,
        )
        await self._analytics.upsert_yearly_analytics(yearly)
