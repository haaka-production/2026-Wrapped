"""Phase 1 foundation tests for FastAPI health, config, and Celery."""

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from techrap.core.config import get_settings
from techrap.main import app
from techrap.workers.celery_app import celery_app, health_ping


def test_liveness_health() -> None:
    """GET /api/v1/health returns 200 ok."""
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "techrap-api",
        "version": "0.1.0",
    }


def test_readiness_health_ready() -> None:
    """GET /api/v1/health/ready returns 200 when MongoDB and Redis are reachable."""
    with (
        patch(
            "techrap.api.v1.health.mongo_manager.ping",
            new=AsyncMock(return_value=True),
        ),
        patch("techrap.api.v1.health._check_redis", new=AsyncMock(return_value=True)),
        TestClient(app) as client,
    ):
        response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "mongodb": "ok",
        "redis": "ok",
    }


def test_readiness_health_degraded() -> None:
    """GET /api/v1/health/ready returns 503 when backing services are unavailable."""
    with (
        patch(
            "techrap.api.v1.health.mongo_manager.ping",
            new=AsyncMock(return_value=False),
        ),
        patch("techrap.api.v1.health._check_redis", new=AsyncMock(return_value=False)),
        TestClient(app) as client,
    ):
        response = client.get("/api/v1/health/ready")
    assert response.status_code == 503
    assert response.json() == {
        "status": "degraded",
        "mongodb": "unavailable",
        "redis": "unavailable",
    }


def test_settings_cors_parsing() -> None:
    """Settings parses CORS_ORIGINS into a clean list."""
    settings = get_settings()
    assert isinstance(settings.cors_origin_list, list)
    assert "http://localhost:3000" in settings.cors_origin_list


def test_celery_app_and_health_task() -> None:
    """Celery app is configured and health_ping returns ok."""
    assert celery_app.main == "techrap"
    assert health_ping() == {"status": "ok"}
