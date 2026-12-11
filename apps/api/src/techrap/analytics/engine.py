"""Deterministic annual analytics engine with strict data-honesty rules."""

from collections import Counter
from typing import Any

from techrap.integrations.base import MetricKind
from techrap.integrations.registry import PLATFORMS
from techrap.models.analytics import YearlyAnalyticsDocument

MONTH_NAMES = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]


def _classify_personality(
    summary: dict[str, int | None],
    top_languages: list[dict[str, Any]],
    platforms_present: set[str],
) -> dict[str, str]:
    """Deterministically classify developer personality from verified metrics."""
    deployments = summary.get("deployments") or 0
    problems = summary.get("problems_solved") or 0
    contributions = summary.get("total_contributions") or 0
    articles = summary.get("articles_published") or 0
    langs = {str(item["language"]).lower() for item in top_languages}

    if articles >= 5:
        return {
            "title": "The Technical Creator",
            "reason": "Published technical articles and shared developer knowledge.",
        }
    if deployments >= 10 and ({"vercel", "render"} & platforms_present):
        if contributions >= 100 and (langs & {"typescript", "javascript", "tsx"}):
            return {
                "title": "The Full Stack Builder",
                "reason": (
                    "Combined active coding contributions with frequent "
                    "production deployments."
                ),
            }
        return {
            "title": "The Cloud Engineer",
            "reason": (
                "Shipped consistent production and preview deployments "
                "across cloud platforms."
            ),
        }
    if problems >= 30 or (
        {"codeforces", "leetcode"} & platforms_present
        and problems > 0
        and contributions == 0
    ):
        return {
            "title": "The Competitive Programmer",
            "reason": "Focused on algorithmic problem solving and coding contests.",
        }
    if contributions >= 200 and (langs & {"python", "go", "rust", "java"}):
        return {
            "title": "The Backend Architect",
            "reason": "High contribution volume centered on backend systems languages.",
        }
    if contributions > 0:
        return {
            "title": "The Open Source Explorer",
            "reason": "Built and contributed consistently across repositories.",
        }
    return {
        "title": "The Full Stack Builder",
        "reason": "Connected developer accounts ready for full-year tracking.",
    }


def _compute_achievements(
    summary: dict[str, int | None],
    connections: list[dict[str, Any]],
    lifetime_stats: dict[str, Any],
) -> list[dict[str, Any]]:
    """Derive deterministic milestones from verified activity."""
    achievements: list[dict[str, Any]] = []
    contributions = summary.get("total_contributions")
    if contributions is not None and contributions >= 100:
        achievements.append(
            {
                "id": "century-commits",
                "title": "Century Contributor",
                "description": (
                    f"Recorded {contributions} verified contributions this year."
                ),
                "platform": "github",
                "is_verified": True,
            }
        )
    deployments = summary.get("deployments")
    if deployments is not None and deployments >= 5:
        achievements.append(
            {
                "id": "cloud-shipper",
                "title": "Cloud Shipper",
                "description": f"Triggered {deployments} tracked deployments.",
                "platform": "cloud",
                "is_verified": True,
            }
        )
    problems = summary.get("problems_solved")
    if problems is not None and problems >= 20:
        achievements.append(
            {
                "id": "problem-solver",
                "title": "Algorithmic Grinder",
                "description": (
                    f"Solved {problems} verified problems in the reporting year."
                ),
                "platform": "competitive",
                "is_verified": True,
            }
        )
    if len(connections) >= 2:
        achievements.append(
            {
                "id": "multi-platform",
                "title": "Connected Developer",
                "description": f"Linked {len(connections)} developer platforms.",
                "platform": "techrap",
                "is_verified": True,
            }
        )
    if lifetime_stats:
        achievements.append(
            {
                "id": "lifetime-milestone",
                "title": "Lifetime Tracker",
                "description": "Captured verified lifetime problem-solving snapshots.",
                "platform": "competitive",
                "is_verified": True,
            }
        )
    return achievements


def compute_yearly_analytics(
    *,
    session_id: str,
    year: int,
    connections: list[dict[str, Any]],
    events: list[dict[str, Any]],
    snapshots: list[dict[str, Any]],
) -> YearlyAnalyticsDocument:
    """Compute honest, deterministic annual analytics from normalized data."""
    connected_platforms = {str(c["platform"]) for c in connections}
    events_by_platform: Counter[str] = Counter()
    monthly_counts: Counter[int] = Counter()
    language_counts: Counter[str] = Counter()

    contrib_sum = 0
    has_contrib_data = False
    problems_sum = 0
    has_problem_events = False
    repos_created = 0
    has_repo_events = False
    prs_merged = 0
    has_pr_data = False
    deployments_count = 0
    has_deploy_data = False
    articles_count = 0
    has_article_data = False

    for ev in events:
        platform = str(ev.get("platform", ""))
        ev_type = str(ev.get("event_type", ""))
        month = int(ev.get("month", 0))
        meta = ev.get("metadata") or {}
        events_by_platform[platform] += 1

        if ev_type == "commit_created":
            has_contrib_data = True
            count = int(meta.get("count", 1))
            contrib_sum += count
            if 1 <= month <= 12:
                monthly_counts[month] += count
        elif ev_type == "repository_created":
            has_repo_events = True
            repos_created += 1
            if 1 <= month <= 12:
                monthly_counts[month] += 1
            lang = meta.get("language")
            if lang:
                language_counts[str(lang)] += 1
        elif ev_type in {"pull_request_merged", "pull_request_opened"}:
            has_pr_data = True
            if ev_type == "pull_request_merged":
                prs_merged += 1
            if 1 <= month <= 12:
                monthly_counts[month] += 1
        elif ev_type == "problem_solved":
            has_problem_events = True
            problems_sum += int(meta.get("submissions", 1))
            if 1 <= month <= 12:
                monthly_counts[month] += 1
        elif ev_type in {"deployment_succeeded", "deployment_attempted"}:
            has_deploy_data = True
            deployments_count += 1
            if 1 <= month <= 12:
                monthly_counts[month] += 1
        elif ev_type == "article_published":
            has_article_data = True
            articles_count += 1
            if 1 <= month <= 12:
                monthly_counts[month] += 1

    lifetime_stats: dict[str, Any] = {}
    for snap in snapshots:
        kind = str(snap.get("kind", ""))
        platform = str(snap.get("platform", ""))
        metrics = snap.get("metrics") or {}
        if kind == MetricKind.LIFETIME_TOTAL.value:
            lifetime_stats[platform] = {
                "kind": kind,
                "period_key": snap.get("period_key"),
                "metrics": metrics,
            }
        elif kind == MetricKind.PERIOD_ACTIVITY.value and platform == "github":
            if "total_contributions" in metrics and not has_contrib_data:
                has_contrib_data = True
                contrib_sum = int(metrics["total_contributions"])
            if "pull_requests" in metrics and not has_pr_data:
                has_pr_data = True
                prs_merged = int(metrics["pull_requests"])

    summary: dict[str, int | None] = {
        "total_contributions": contrib_sum if has_contrib_data else None,
        "problems_solved": problems_sum if has_problem_events else None,
        "repositories_created": repos_created if has_repo_events else None,
        "pull_requests_merged": prs_merged if has_pr_data else None,
        "deployments": deployments_count if has_deploy_data else None,
        "articles_published": articles_count if has_article_data else None,
    }

    has_any_events = len(events) > 0
    monthly_activity = [
        {
            "month": m,
            "label": MONTH_NAMES[m - 1],
            "count": monthly_counts[m] if has_any_events else None,
        }
        for m in range(1, 13)
    ]

    most_active_month: dict[str, Any] | None = None
    if monthly_counts:
        top_m, top_count = monthly_counts.most_common(1)[0]
        most_active_month = {
            "month": top_m,
            "label": MONTH_NAMES[top_m - 1],
            "count": top_count,
        }

    total_lang_hits = sum(language_counts.values())
    top_languages = [
        {
            "language": lang,
            "count": count,
            "percentage": round((count / total_lang_hits) * 100, 1)
            if total_lang_hits
            else 0.0,
        }
        for lang, count in language_counts.most_common(6)
    ]

    top_platforms = [
        {"platform": plat, "events": count}
        for plat, count in events_by_platform.most_common()
    ]

    coverage: list[dict[str, Any]] = []
    synced_count = 0
    for conn in connections:
        plat = str(conn["platform"])
        adapter_cls = PLATFORMS.get(plat)
        cap = adapter_cls.capability if adapter_cls else None
        is_synced = conn.get("last_synced_at") is not None
        if is_synced:
            synced_count += 1
        coverage.append(
            {
                "platform": plat,
                "username": conn.get("username"),
                "historical_coverage": (
                    cap.historical_coverage.value if cap else "unknown"
                ),
                "last_synced_at": conn.get("last_synced_at"),
                "events_captured": events_by_platform[plat],
                "is_user_provided": conn.get("auth_type") == "manual",
            }
        )

    completeness = round(synced_count / len(connections), 2) if connections else 0.0
    personality = _classify_personality(summary, top_languages, connected_platforms)
    achievements = _compute_achievements(summary, connections, lifetime_stats)

    return YearlyAnalyticsDocument(
        session_id=session_id,
        year=year,
        data_completeness=completeness,
        summary=summary,
        coverage=coverage,
        lifetime_stats=lifetime_stats,
        top_languages=top_languages,
        top_platforms=top_platforms,
        monthly_activity=monthly_activity,
        most_active_month=most_active_month,
        achievements=achievements,
        developer_personality=personality,
    )
