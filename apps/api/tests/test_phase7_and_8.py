"""Phase 7 & 8 tests: additional adapters, rate limiting, and security headers."""

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from techrap.integrations.devto.adapter import DevToAdapter
from techrap.integrations.huggingface.adapter import HuggingFaceAdapter
from techrap.integrations.kaggle.adapter import KaggleAdapter
from techrap.integrations.npm.adapter import NpmAdapter
from techrap.integrations.registry import PLATFORMS
from techrap.integrations.stackoverflow.adapter import StackOverflowAdapter
from techrap.main import app


def test_public_platforms_registered_and_private_excluded() -> None:
    """Public registry includes only public-data platforms (no private-only ones)."""
    expected = {
        "github",
        "leetcode",
        "geeksforgeeks",
        "codeforces",
        "huggingface",
        "kaggle",
        "stackoverflow",
        "devto",
        "npm",
    }
    assert expected <= set(PLATFORMS.keys())
    assert "vercel" not in PLATFORMS
    assert "render" not in PLATFORMS
    assert "gitlab" not in PLATFORMS


async def test_phase7_adapters_with_mocked_apis() -> None:
    """Verify HuggingFace, DevTo, StackOverflow, npm, and Kaggle."""
    hf = HuggingFaceAdapter()
    with patch(
        "techrap.integrations.huggingface.adapter.HuggingFaceClient.get_author_items",
        new=AsyncMock(
            return_value=[{"id": "user/model-1", "createdAt": "2026-05-01T00:00:00Z"}]
        ),
    ):
        await hf.connect({"username": "hf_user"})
        raw_hf = await hf.fetch_activity("2026-01-01", "2026-12-31")
    norm_hf = await hf.normalize(raw_hf)
    assert len(norm_hf["events"]) == 3  # model, space, dataset mocked identically

    devto = DevToAdapter()
    with patch(
        "techrap.integrations.devto.adapter.DevToClient.get_articles",
        new=AsyncMock(
            return_value=[
                {
                    "id": 101,
                    "title": "TechRap 2026",
                    "published_at": "2026-07-15T12:00:00Z",
                    "positive_reactions_count": 42,
                    "url": "https://dev.to/u/techrap",
                }
            ]
        ),
    ):
        await devto.connect({"username": "devto_user"})
        raw_dt = await devto.fetch_activity("2026-01-01", "2026-12-31")
    norm_dt = await devto.normalize(raw_dt)
    assert norm_dt["events"][0]["event_type"] == "article_published"

    so = StackOverflowAdapter()
    with (
        patch(
            "techrap.integrations.stackoverflow.adapter.StackOverflowClient.get_user_by_id",
            new=AsyncMock(
                return_value={
                    "user_id": 12345,
                    "display_name": "SO_Dev",
                    "reputation": 9500,
                    "badge_counts": {"gold": 1, "silver": 5, "bronze": 12},
                }
            ),
        ),
        patch(
            "techrap.integrations.stackoverflow.adapter.StackOverflowClient.get_user_answers",
            new=AsyncMock(
                return_value=[
                    {"answer_id": 999, "creation_date": 1780000000, "score": 5}
                ]
            ),
        ),
    ):
        await so.connect({"username": "12345"})
        raw_so = await so.fetch_activity("2026-01-01", "2026-12-31")
    norm_so = await so.normalize(raw_so)
    assert norm_so["snapshots"][0]["kind"] == "lifetime_total"

    npm = NpmAdapter()
    with patch(
        "techrap.integrations.npm.adapter.NpmClient.get_packages_by_maintainer",
        new=AsyncMock(
            return_value=[
                {
                    "name": "techrap-cli",
                    "version": "1.0.0",
                    "date": "2026-08-01T00:00:00Z",
                }
            ]
        ),
    ):
        await npm.connect({"username": "npm_dev"})
        raw_npm = await npm.fetch_activity("2026-01-01", "2026-12-31")
    norm_npm = await npm.normalize(raw_npm)
    assert norm_npm["events"][0]["event_type"] == "package_published"

    kaggle = KaggleAdapter()
    await kaggle.connect({"username": "kaggle_dev"})
    assert (await kaggle.normalize([{"start_date": "2026-01-01"}]))["snapshots"][0][
        "kind"
    ] == "lifetime_total"


def test_security_headers_present_on_responses() -> None:
    """Responses include hardened security headers."""
    with TestClient(app) as client:
        res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
