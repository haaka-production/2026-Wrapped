"""Synchronization endpoints: sync all or one profile, and inspect job status."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from techrap.auth.dependencies import get_current_session, get_db, verify_csrf
from techrap.core.config import get_settings
from techrap.schemas.analytics import SyncJobResponse, SyncStartRequest
from techrap.services.sync_service import SyncService

router = APIRouter(prefix="/sync", tags=["sync"])


@router.post(
    "",
    response_model=list[SyncJobResponse],
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(verify_csrf)],
    summary="Start synchronization for all linked public profiles in session",
)
async def sync_all_profiles(
    payload: SyncStartRequest | None = None,
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> list[SyncJobResponse]:
    """Queue (or run inline) sync jobs for all profiles in the anonymous session."""
    req = payload or SyncStartRequest()
    service = SyncService(db, get_settings())
    return await service.enqueue_all_for_session(
        session_id=str(session["session_id"]),
        year=req.year,
        run_inline=req.run_inline,
    )


@router.post(
    "/{connection_id}",
    response_model=SyncJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(verify_csrf)],
    summary="Start synchronization job for a single linked profile",
)
async def start_sync(
    connection_id: str,
    payload: SyncStartRequest | None = None,
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> SyncJobResponse:
    """Queue (or run inline) a sync job for a specific profile link."""
    req = payload or SyncStartRequest()
    service = SyncService(db, get_settings())
    try:
        return await service.enqueue_sync(
            session_id=str(session["session_id"]),
            connection_id=connection_id,
            year=req.year,
            run_inline=req.run_inline,
        )
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@router.get(
    "/{job_id}",
    response_model=SyncJobResponse,
    summary="Get synchronization job status",
)
async def get_sync_job(
    job_id: str,
    db: AsyncDatabase = Depends(get_db),
    session: dict[str, Any] = Depends(get_current_session),
) -> SyncJobResponse:
    """Return status of a synchronization job owned by the anonymous session."""
    service = SyncService(db, get_settings())
    job = await service.get_job_status(str(session["session_id"]), job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Sync job not found."
        )
    return job
