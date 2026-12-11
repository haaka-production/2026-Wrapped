"""Celery background tasks for platform synchronization."""

import asyncio

from techrap.core.config import get_settings
from techrap.database.mongo import mongo_manager
from techrap.services.sync_service import SyncService
from techrap.workers.celery_app import celery_app


async def _run_sync_async(job_id: str) -> None:
    db = mongo_manager.get_database()
    service = SyncService(db, get_settings())
    await service.run_sync_job(job_id)


@celery_app.task(name="techrap.workers.sync_connection")
def sync_connection_task(job_id: str) -> dict[str, str]:
    """Execute a queued platform sync job inside the Celery worker."""
    asyncio.run(_run_sync_async(job_id))
    return {"job_id": job_id, "status": "processed"}
