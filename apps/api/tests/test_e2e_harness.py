"""Full end-to-end test exercising the anonymous, public-data, MCP-powered flow."""

from contextlib import ExitStack

from fastapi.testclient import TestClient

from techrap.harness.mocks import build_harness_app, install_harness_mocks


def test_full_anonymous_mcp_e2e_harness() -> None:
    """Walk through the complete anonymous TechRap 2026 journey end-to-end."""
    with ExitStack() as stack:
        install_harness_mocks(stack)
        harness_app = build_harness_app()

        with TestClient(harness_app) as client:
            # 1. Health check
            assert client.get("/api/v1/health").status_code == 200

            # 2. Start anonymous session (no Google Sign-In)
            sess = client.post("/api/v1/sessions/anonymous")
            assert sess.status_code == 201
            csrf = client.cookies["techrap_csrf"]

            # 3. Discover public platforms (9 working public integrations)
            platforms = client.get("/api/v1/platforms").json()["platforms"]
            assert len(platforms) == 9

            # 4. Link public GitHub, LeetCode, Dev.to profiles (no OAuth/tokens)
            profile_ids: list[str] = []
            for payload in [
                {"platform": "github", "username": "ada-dev"},
                {"platform": "leetcode", "username": "ada_lc"},
                {"platform": "devto", "username": "ada"},
            ]:
                res = client.post(
                    "/api/v1/profiles",
                    json=payload,
                    headers={"X-CSRF-Token": csrf},
                )
                assert res.status_code == 201
                profile_ids.append(res.json()["id"])

            # 5. Sync all profiles through MCP, then re-sync to verify idempotency
            s1 = client.post(
                "/api/v1/sync",
                json={"year": 2026, "run_inline": True},
                headers={"X-CSRF-Token": csrf},
            )
            assert s1.status_code == 202
            assert all(j["status"] == "succeeded" for j in s1.json())

            analytics_first = client.get("/api/v1/analytics/2026").json()
            client.post(
                f"/api/v1/sync/{profile_ids[0]}",
                json={"year": 2026, "run_inline": True},
                headers={"X-CSRF-Token": csrf},
            )
            analytics_second = client.get("/api/v1/analytics/2026").json()
            assert (
                analytics_first["summary"]["repositories_created"]
                == analytics_second["summary"]["repositories_created"]
                == 2
            )
            assert analytics_second["summary"]["articles_published"] == 1
            # LeetCode lifetime (312) separated from 2026 submissions (4 + 6 = 10)
            assert analytics_second["summary"]["problems_solved"] == 10
            assert (
                analytics_second["lifetime_stats"]["leetcode"]["metrics"][
                    "total_solved"
                ]
                == 312
            )
            assert analytics_second["data_completeness"] == 1.0

            # 6. Monthly breakdown
            monthly = client.get("/api/v1/analytics/2026/monthly")
            assert monthly.status_code == 200
            assert len(monthly.json()["monthly_activity"]) == 12

            # 7. Generate Wrapped (private by default)
            wrapped = client.post(
                "/api/v1/wrapped/2026/generate",
                headers={"X-CSRF-Token": csrf},
            )
            assert wrapped.status_code == 200
            assert wrapped.json()["visibility"] == "private"

            # 8. Publish via random share token -> retrieve -> revoke
            share = client.post(
                "/api/v1/wrapped/2026/share",
                headers={"X-CSRF-Token": csrf},
            )
            assert share.status_code == 200
            token = share.json()["share_token"]
            pub = client.get(f"/api/v1/public/{token}")
            assert pub.status_code == 200
            assert pub.json()["year"] == 2026

            assert (
                client.delete(
                    "/api/v1/wrapped/2026/share",
                    headers={"X-CSRF-Token": csrf},
                ).status_code
                == 200
            )
            assert client.get(f"/api/v1/public/{token}").status_code == 404

            # 9. Revoke anonymous session
            assert (
                client.delete(
                    "/api/v1/sessions/current",
                    headers={"X-CSRF-Token": csrf},
                ).status_code
                == 200
            )
            assert client.get("/api/v1/sessions/current").status_code == 401
