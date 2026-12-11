"""Phase 3 & 4 tests: MCP sync, deduplication, retry/dead-letter, share tokens."""

from collections.abc import Generator
from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from bson import ObjectId
from fastapi.testclient import TestClient

from techrap.auth.dependencies import get_db
from techrap.core.config import get_settings
from techrap.harness.memory_db import InMemoryDatabase
from techrap.main import app
from techrap.mcp.schemas import MCPCoverage, MCPToolResponse, MCPToolStatus
from techrap.services.sync_service import SyncService


@pytest.fixture()
def fake_db() -> Generator[InMemoryDatabase, None, None]:
    db = InMemoryDatabase()
    app.dependency_overrides[get_db] = lambda: db
    yield db
    app.dependency_overrides.clear()


def test_mcp_sync_deduplication_and_share_token_lifecycle(
    fake_db: InMemoryDatabase,
) -> None:
    """Test anon session -> discovery -> MCP sync -> analytics -> share token."""
    mock_mcp_res = MCPToolResponse(
        platform="github",
        username="grace",
        profile_url="https://github.com/grace",
        year=2026,
        data={
            "events": [
                {
                    "platform": "github",
                    "event_type": "commit_created",
                    "event_id": "gh-pub-push-1",
                    "occurred_at": "2026-04-10T12:00:00Z",
                    "year": 2026,
                    "month": 4,
                    "metadata": {"count": 120},
                    "source_url": "https://github.com/grace/compiler",
                    "is_verified": True,
                },
                {
                    "platform": "github",
                    "event_type": "repository_created",
                    "event_id": "gh-pub-repo-grace-compiler",
                    "occurred_at": "2026-04-01T08:00:00Z",
                    "year": 2026,
                    "month": 4,
                    "metadata": {"repository": "compiler", "language": "Python"},
                    "source_url": "https://github.com/grace/compiler",
                    "is_verified": True,
                },
            ],
            "snapshots": [],
        },
        metrics={"events_count": 2},
        data_sources=["github:public_api"],
        coverage=MCPCoverage(
            start_date="2026-01-01",
            end_date="2026-12-31",
            completeness="partial",
        ),
        status=MCPToolStatus.PARTIAL,
    )

    with (
        patch(
            "techrap.mcp.client.TechRapMCPClient.fetch_public_activity",
            new=AsyncMock(return_value=mock_mcp_res),
        ),
        patch(
            "techrap.mcp.client.TechRapMCPClient.discover_public_profiles",
            new=AsyncMock(
                return_value={
                    "status": "success",
                    "source_platform": "github",
                    "source_username": "grace",
                    "profiles": [
                        {
                            "platform": "devto",
                            "username": "grace_dev",
                            "profile_url": "https://dev.to/grace_dev",
                            "evidence": "public_profile_link",
                        }
                    ],
                }
            ),
        ),
        TestClient(app) as client,
    ):
        # 1. Create anonymous session
        client.post("/api/v1/sessions/anonymous")
        csrf = client.cookies["techrap_csrf"]

        # 2. Discover linked profiles via MCP
        disc = client.post(
            "/api/v1/discovery",
            json={"platform": "github", "username_or_url": "grace"},
            headers={"X-CSRF-Token": csrf},
        )
        assert disc.status_code == 200
        assert disc.json()["profiles"][0]["platform"] == "devto"

        # 3. Link public GitHub profile
        prof = client.post(
            "/api/v1/profiles",
            json={"platform": "github", "username": "grace"},
            headers={"X-CSRF-Token": csrf},
        )
        assert prof.status_code == 201
        profile_id = prof.json()["id"]

        # 4. Sync twice via POST /api/v1/sync -> zero duplicate events
        s1 = client.post(
            f"/api/v1/sync/{profile_id}",
            json={"year": 2026, "run_inline": True},
            headers={"X-CSRF-Token": csrf},
        )
        assert s1.status_code == 202
        assert s1.json()["status"] == "succeeded"
        assert len(fake_db["activity_events"].docs) == 2

        s2 = client.post(
            "/api/v1/sync",
            json={"year": 2026, "run_inline": True},
            headers={"X-CSRF-Token": csrf},
        )
        assert s2.status_code == 202
        assert len(fake_db["activity_events"].docs) == 2

        # 5. Analytics honesty: missing metrics are None
        analytics = client.get("/api/v1/analytics/2026").json()
        assert analytics["summary"]["total_contributions"] == 120
        assert analytics["summary"]["repositories_created"] == 1
        assert analytics["summary"]["deployments"] is None
        assert analytics["top_languages"][0]["language"] == "Python"

        # 6. Generate Wrapped (private by default)
        wrapped = client.post(
            "/api/v1/wrapped/2026/generate",
            headers={"X-CSRF-Token": csrf},
        ).json()
        assert wrapped["visibility"] == "private"
        assert len(wrapped["story"]) == 13

        # 7. Publish via random share token -> retrieve publicly -> revoke
        share_res = client.post(
            "/api/v1/wrapped/2026/share",
            headers={"X-CSRF-Token": csrf},
        )
        assert share_res.status_code == 200
        share_token = share_res.json()["share_token"]
        assert "/share/" in share_res.json()["share_url"]

        pub = client.get(f"/api/v1/public/{share_token}")
        assert pub.status_code == 200
        assert pub.json()["year"] == 2026
        assert "session_id" not in pub.json()

        revoke_res = client.delete(
            "/api/v1/wrapped/2026/share",
            headers={"X-CSRF-Token": csrf},
        )
        assert revoke_res.status_code == 200
        assert client.get(f"/api/v1/public/{share_token}").status_code == 404


async def test_sync_retry_and_dead_letter(fake_db: InMemoryDatabase) -> None:
    """Failing MCP syncs increment attempts with backoff and hit dead_letter at 3."""
    session_id = str(ObjectId())
    conn_id = ObjectId()
    fake_db["platform_connections"].docs.append(
        {
            "_id": conn_id,
            "session_id": session_id,
            "platform": "codeforces",
            "username": "broken_handle",
        }
    )
    job_id = ObjectId()
    fake_db["platform_sync_jobs"].docs.append(
        {
            "_id": job_id,
            "session_id": session_id,
            "connection_id": str(conn_id),
            "platform": "codeforces",
            "year": 2026,
            "status": "queued",
            "attempts": 0,
            "created_at": datetime.now(),
        }
    )

    service = SyncService(fake_db, get_settings())  # type: ignore[arg-type]
    rate_limited = MCPToolResponse(
        platform="codeforces",
        username="broken_handle",
        year=2026,
        coverage=MCPCoverage(
            start_date="2026-01-01",
            end_date="2026-12-31",
            completeness="unavailable",
        ),
        status=MCPToolStatus.RATE_LIMITED,
        error_message="Rate limit exceeded",
    )
    with patch(
        "techrap.mcp.client.TechRapMCPClient.fetch_public_activity",
        new=AsyncMock(return_value=rate_limited),
    ):
        await service.run_sync_job(str(job_id))
        job1 = await service.get_job_status(session_id, str(job_id))
        assert job1 is not None and job1.status == "failed" and job1.attempts == 1

        await service.run_sync_job(str(job_id))
        await service.run_sync_job(str(job_id))
        job3 = await service.get_job_status(session_id, str(job_id))
        assert job3 is not None and job3.status == "dead_letter" and job3.attempts == 3
