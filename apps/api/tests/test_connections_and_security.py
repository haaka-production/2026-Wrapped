"""Tests for SSRF protection, public platform catalog, and session-scoped profiles."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from techrap.auth.dependencies import get_db
from techrap.core.ssrf import SSRFError, validate_profile_url
from techrap.harness.memory_db import InMemoryDatabase
from techrap.main import app


@pytest.fixture()
def fake_db() -> Generator[InMemoryDatabase, None, None]:
    db = InMemoryDatabase()
    app.dependency_overrides[get_db] = lambda: db
    yield db
    app.dependency_overrides.clear()


def test_ssrf_blocks_private_and_disallowed_urls() -> None:
    """SSRF validator blocks localhost, metadata IPs, and disallowed hosts."""
    with pytest.raises(SSRFError):
        validate_profile_url("http://127.0.0.1:8080/admin", resolve_dns=False)

    with pytest.raises(SSRFError):
        validate_profile_url(
            "http://169.254.169.254/latest/meta-data", resolve_dns=False
        )

    with pytest.raises(SSRFError):
        validate_profile_url("file:///etc/passwd", resolve_dns=False)

    with pytest.raises(SSRFError):
        validate_profile_url(
            "https://evil.example.com/user",
            allowed_hosts={"github.com"},
            resolve_dns=False,
        )

    valid = validate_profile_url(
        "https://github.com/octocat",
        allowed_hosts={"github.com"},
        resolve_dns=False,
    )
    assert valid == "https://github.com/octocat"


def test_public_platforms_and_profiles_lifecycle(fake_db: InMemoryDatabase) -> None:
    """Test GET /platforms (public-only) and session-scoped /profiles CRUD."""
    with TestClient(app) as client:
        # 1. Public platform catalog excludes private-only platforms
        platforms_res = client.get("/api/v1/platforms")
        assert platforms_res.status_code == 200
        ids = {p["id"] for p in platforms_res.json()["platforms"]}
        assert {"github", "leetcode", "codeforces", "devto", "huggingface"} <= ids
        assert "vercel" not in ids
        assert "render" not in ids
        assert "gitlab" not in ids

        # 2. Unauthenticated /profiles returns 401
        assert client.get("/api/v1/profiles").status_code == 401

        # 3. Create anonymous session
        client.post("/api/v1/sessions/anonymous")
        csrf = client.cookies["techrap_csrf"]

        # 4. SSRF / invalid profile URL is rejected
        bad_res = client.post(
            "/api/v1/profiles",
            json={"platform": "github", "profile_url": "http://127.0.0.1/octocat"},
            headers={"X-CSRF-Token": csrf},
        )
        assert bad_res.status_code == 400

        # 5. Link public GitHub profile
        link_res = client.post(
            "/api/v1/profiles",
            json={"platform": "github", "profile_url": "https://github.com/octocat"},
            headers={"X-CSRF-Token": csrf},
        )
        assert link_res.status_code == 201
        body = link_res.json()
        assert body["platform"] == "github"
        assert body["username"] == "octocat"
        assert body["auth_type"] == "public_profile"

        # Verify no tokens stored in DB
        stored = fake_db["platform_connections"].docs[0]
        assert "access_token_encrypted" not in stored

        # 6. List & remove profile
        assert len(client.get("/api/v1/profiles").json()) == 1
        del_res = client.delete(
            f"/api/v1/profiles/{body['id']}",
            headers={"X-CSRF-Token": csrf},
        )
        assert del_res.status_code == 200
        assert len(fake_db["platform_connections"].docs) == 0
