"""Health check endpoints for liveness and readiness."""

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from redis.asyncio import Redis

from techrap.core.config import get_settings
from techrap.database.mongo import mongo_manager

router = APIRouter(prefix="/health", tags=["health"])


class HealthResponse(BaseModel):
    """Liveness health response."""

    status: str
    service: str
    version: str


class ReadinessResponse(BaseModel):
    """Readiness health response including backing services."""

    status: str
    mongodb: str
    redis: str


async def _check_redis(redis_url: str) -> bool:
    """Ping Redis and return True if reachable."""
    client: Redis | None = None
    try:
        client = Redis.from_url(redis_url, socket_connect_timeout=2, socket_timeout=2)
        return bool(await client.ping())
    except Exception:
        return False
    finally:
        if client is not None:
            await client.aclose()


@router.get("", response_model=HealthResponse, summary="Liveness check")
async def health_check() -> HealthResponse:
    """Return basic service liveness status."""
    return HealthResponse(status="ok", service="techrap-api", version="0.1.0")


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Readiness check (MongoDB + Redis)",
)
async def readiness_check() -> JSONResponse:
    """Check connectivity to MongoDB and Redis."""
    settings = get_settings()
    mongo_ok = await mongo_manager.ping()
    redis_ok = await _check_redis(settings.redis_url)

    payload = ReadinessResponse(
        status="ready" if (mongo_ok and redis_ok) else "degraded",
        mongodb="ok" if mongo_ok else "unavailable",
        redis="ok" if redis_ok else "unavailable",
    )
    http_status = (
        status.HTTP_200_OK
        if (mongo_ok and redis_ok)
        else status.HTTP_503_SERVICE_UNAVAILABLE
    )
    return JSONResponse(status_code=http_status, content=payload.model_dump())
