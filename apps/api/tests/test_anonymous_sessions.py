"""Phase 2 tests: anonymous session creation, resumption, expiry, and revocation."""

from collections.abc import Generator
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from techrap.auth.dependencies import get_db
from techrap.harness.memory_db import InMemoryDatabase
from techrap.main import app
from techrap.models import utc_now


@pytest.fixture()
def anon_db() -> Generator[InMemoryDatabase, None, None]:
    """Provide an isolated in-memory DB for anonymous session tests."""
    db = InMemoryDatabase()
    app.dependency_overrides[get_db] = lambda: db
    yield db
    app.dependency_overrides.clear()


def test_anonymous_session_lifecycle(anon_db: InMemoryDatabase) -> None:
    """Test create -> resume -> current -> expiry -> revoke."""
    with TestClient(app) as client:
        # 1. Unauthenticated /sessions/current returns 401
        assert client.get("/api/v1/sessions/current").status_code == 401

        # 2. Create anonymous session
        create_res = client.post("/api/v1/sessions/anonymous")
        assert create_res.status_code == 201
        body = create_res.json()
        assert body["status"] == "active"
        assert "session_id" in body
        assert "email" not in body
        assert "techrap_anon_session" in client.cookies
        assert "techrap_csrf" in client.cookies

        # Stored doc has no PII
        stored = anon_db["anonymous_sessions"].docs[0]
        assert "email" not in stored
        assert "google_id" not in stored
        assert stored["session_hash"] != client.cookies["techrap_anon_session"]

        # 3. Calling POST /sessions/anonymous again resumes same session
        resume_res = client.post("/api/v1/sessions/anonymous")
        assert resume_res.status_code == 201
        assert resume_res.json()["session_id"] == body["session_id"]
        assert len(anon_db["anonymous_sessions"].docs) == 1

        # 4. GET /sessions/current succeeds
        cur_res = client.get("/api/v1/sessions/current")
        assert cur_res.status_code == 200
        assert cur_res.json()["session_id"] == body["session_id"]

        # 5. DELETE /sessions/current requires CSRF
        assert client.delete("/api/v1/sessions/current").status_code == 403

        csrf = client.cookies["techrap_csrf"]
        del_res = client.delete(
            "/api/v1/sessions/current", headers={"X-CSRF-Token": csrf}
        )
        assert del_res.status_code == 200
        assert del_res.json() == {"status": "revoked"}

        # 6. Subsequent /sessions/current returns 401
        assert client.get("/api/v1/sessions/current").status_code == 401


def test_expired_anonymous_session_rejected(anon_db: InMemoryDatabase) -> None:
    """Expired anonymous sessions are rejected with 401."""
    with TestClient(app) as client:
        client.post("/api/v1/sessions/anonymous")
        anon_db["anonymous_sessions"].docs[0]["expires_at"] = utc_now() - timedelta(
            minutes=5
        )
        assert client.get("/api/v1/sessions/current").status_code == 401
