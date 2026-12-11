"""Normalizer converting raw GitHub responses into TechRap events & snapshots."""

from typing import Any

from techrap.integrations.base import (
    MetricKind,
    NormalizedActivityEvent,
    NormalizedSnapshotMetric,
)


def normalize_github_activity(raw_items: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize raw GitHub contribution days and repositories."""
    events: list[dict[str, Any]] = []
    snapshots: list[dict[str, Any]] = []

    for item in raw_items:
        login = str(item.get("login", ""))
        for day in item.get("contribution_days", []):
            count = int(day.get("contributionCount", 0))
            date_str = str(day.get("date", ""))
            if count <= 0 or len(date_str) < 7:
                continue
            year = int(date_str[:4])
            month = int(date_str[5:7])
            events.append(
                NormalizedActivityEvent(
                    platform="github",
                    event_type="commit_created",
                    event_id=f"gh-contrib-{login}-{date_str}",
                    occurred_at=f"{date_str}T12:00:00Z",
                    year=year,
                    month=month,
                    metadata={"count": count, "login": login},
                    source_url=f"https://github.com/{login}",
                    is_verified=True,
                ).model_dump()
            )

        for repo in item.get("repositories", []):
            created_at = str(repo.get("createdAt", ""))
            if len(created_at) >= 7:
                year = int(created_at[:4])
                month = int(created_at[5:7])
                lang = (repo.get("primaryLanguage") or {}).get("name")
                events.append(
                    NormalizedActivityEvent(
                        platform="github",
                        event_type="repository_created",
                        event_id=f"gh-repo-{login}-{repo.get('name')}",
                        occurred_at=created_at,
                        year=year,
                        month=month,
                        metadata={
                            "repository": repo.get("name"),
                            "language": lang,
                            "stars": int(repo.get("stargazerCount", 0)),
                        },
                        source_url=repo.get("url"),
                        is_verified=True,
                    ).model_dump()
                )

        if "total_contributions" in item:
            year = int(str(item.get("start_date", "2026"))[:4])
            snapshots.append(
                NormalizedSnapshotMetric(
                    platform="github",
                    period_key=str(year),
                    year=year,
                    kind=MetricKind.PERIOD_ACTIVITY,
                    metrics={
                        "total_contributions": int(item.get("total_contributions", 0)),
                        "pull_requests": int(item.get("pull_requests_count", 0)),
                        "issues": int(item.get("issues_count", 0)),
                    },
                ).model_dump()
            )

        start_date = str(item.get("start_date", "2026-01-01"))
        end_date = str(item.get("end_date", "2026-12-31"))
        target_year = int(start_date[:4])
        public_repos = item.get("public_repos", [])
        public_events = item.get("public_events", [])

        for repo in public_repos:
            created_at = str(repo.get("created_at") or "")
            if len(created_at) >= 10 and (start_date <= created_at[:10] <= end_date):
                events.append(
                    NormalizedActivityEvent(
                        platform="github",
                        event_type="repository_created",
                        event_id=f"gh-pub-repo-{login}-{repo.get('name')}",
                        occurred_at=created_at,
                        year=int(created_at[:4]),
                        month=int(created_at[5:7]),
                        metadata={
                            "repository": repo.get("name"),
                            "language": repo.get("language"),
                            "stars": int(repo.get("stargazers_count", 0)),
                        },
                        source_url=repo.get("html_url"),
                        is_verified=True,
                    ).model_dump()
                )

        for ev in public_events:
            created_at = str(ev.get("created_at") or "")
            ev_id = str(ev.get("id") or "")
            ev_type = str(ev.get("type") or "")
            if not ev_id or len(created_at) < 10:
                continue
            if not (start_date <= created_at[:10] <= end_date):
                continue

            payload = ev.get("payload") or {}
            repo_name = (ev.get("repo") or {}).get("name")
            if ev_type == "PushEvent":
                commits = len(payload.get("commits") or []) or int(
                    payload.get("size", 1)
                )
                events.append(
                    NormalizedActivityEvent(
                        platform="github",
                        event_type="commit_created",
                        event_id=f"gh-pub-push-{ev_id}",
                        occurred_at=created_at,
                        year=int(created_at[:4]),
                        month=int(created_at[5:7]),
                        metadata={"count": commits, "repository": repo_name},
                        source_url=f"https://github.com/{repo_name}"
                        if repo_name
                        else None,
                        is_verified=True,
                    ).model_dump()
                )
            elif ev_type == "PullRequestEvent":
                pr = payload.get("pull_request") or {}
                merged = bool(pr.get("merged"))
                events.append(
                    NormalizedActivityEvent(
                        platform="github",
                        event_type=(
                            "pull_request_merged" if merged else "pull_request_opened"
                        ),
                        event_id=f"gh-pub-pr-{ev_id}",
                        occurred_at=created_at,
                        year=int(created_at[:4]),
                        month=int(created_at[5:7]),
                        metadata={"repository": repo_name},
                        source_url=pr.get("html_url"),
                        is_verified=True,
                    ).model_dump()
                )
            elif ev_type == "IssuesEvent":
                events.append(
                    NormalizedActivityEvent(
                        platform="github",
                        event_type="issue_created",
                        event_id=f"gh-pub-issue-{ev_id}",
                        occurred_at=created_at,
                        year=int(created_at[:4]),
                        month=int(created_at[5:7]),
                        metadata={"repository": repo_name},
                        source_url=(payload.get("issue") or {}).get("html_url"),
                        is_verified=True,
                    ).model_dump()
                )

        if public_repos or public_events:
            snapshots.append(
                NormalizedSnapshotMetric(
                    platform="github",
                    period_key=str(target_year),
                    year=target_year,
                    kind=MetricKind.CAPTURED_TOTAL,
                    metrics={
                        "public_repos_count": len(public_repos),
                        "public_events_captured": len(public_events),
                        "historical_completeness": "partial",
                    },
                ).model_dump()
            )

    return {"events": events, "snapshots": snapshots}
