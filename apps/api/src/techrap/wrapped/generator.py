"""Deterministic Wrapped story generator from verified yearly analytics."""

from typing import Any

from techrap.schemas.analytics import YearlyAnalyticsResponse
from techrap.schemas.wrapped import WrappedSlide


def generate_wrapped_story(
    *,
    analytics: YearlyAnalyticsResponse,
    primary_handle: str | None = None,
) -> list[dict[str, Any]]:
    """Build the 13 reusable Wrapped slides from verified `YearlyAnalyticsResponse`."""
    summary = analytics.summary
    year = analytics.year
    connected_platforms = [c["platform"] for c in analytics.coverage]
    display_handle = primary_handle or (
        next(
            (str(c["username"]) for c in analytics.coverage if c.get("username")),
            "Developer",
        )
    )

    contributions = summary.get("total_contributions")
    problems = summary.get("problems_solved")
    repos = summary.get("repositories_created")
    prs = summary.get("pull_requests_merged")
    deployments = summary.get("deployments")
    articles = summary.get("articles_published")

    slides: list[WrappedSlide] = [
        WrappedSlide(
            id="intro",
            type="intro",
            title=f"{year} was your year in technology.",
            subtitle=(
                "Your year. Your code. Your story — built from public activity."
            ),
            available=True,
            data={"year": year, "data_completeness": analytics.data_completeness},
        ),
        WrappedSlide(
            id="identity",
            type="identity",
            title=display_handle,
            subtitle=(
                f"{len(connected_platforms)} public platform(s) included"
                if connected_platforms
                else "Anonymous TechRap Session"
            ),
            available=True,
            data={
                "handle": display_handle,
                "connected_platforms": connected_platforms,
            },
        ),
        WrappedSlide(
            id="coding_activity",
            type="coding_activity",
            title=(
                f"You made your mark with {contributions:,} contributions."
                if contributions is not None
                else "Coding activity unavailable"
            ),
            subtitle="Verified public contributions across connected coding platforms.",
            available=contributions is not None,
            data={"total_contributions": contributions},
        ),
        WrappedSlide(
            id="contribution_calendar",
            type="contribution_calendar",
            title=(
                f"Peak momentum in {analytics.most_active_month['label']}."
                if analytics.most_active_month
                else "Monthly activity unavailable"
            ),
            subtitle="Month-by-month verified activity distribution.",
            available=analytics.most_active_month is not None,
            data={
                "monthly_activity": analytics.monthly_activity,
                "most_active_month": analytics.most_active_month,
            },
        ),
        WrappedSlide(
            id="languages",
            type="languages",
            title=(
                f"{analytics.top_languages[0]['language']} was your top language."
                if analytics.top_languages
                else "Language breakdown unavailable"
            ),
            subtitle="Derived from public repositories.",
            available=bool(analytics.top_languages),
            data={"top_languages": analytics.top_languages},
        ),
        WrappedSlide(
            id="competitive",
            type="competitive",
            title=(
                f"You solved {problems:,} verified problems in {year}."
                if problems is not None
                else "Competitive problem-solving activity"
            ),
            subtitle=(
                "Lifetime totals are shown separately and never labelled as annual."
            ),
            available=problems is not None or bool(analytics.lifetime_stats),
            data={
                "problems_solved_in_year": problems,
                "lifetime_stats": analytics.lifetime_stats,
            },
        ),
        WrappedSlide(
            id="projects",
            type="projects",
            title=(
                f"You created {repos} public repositories."
                if repos is not None
                else "Repository activity unavailable"
            ),
            subtitle="From ideas to shipped public codebases.",
            available=repos is not None or prs is not None,
            data={"repositories_created": repos, "pull_requests_merged": prs},
        ),
        WrappedSlide(
            id="deployments",
            type="deployments",
            title=(
                f"You shipped {deployments} tracked deployments."
                if deployments is not None
                else "Deployment journey unavailable"
            ),
            subtitle="Deployments require verified event data.",
            available=deployments is not None,
            data={"deployments": deployments},
        ),
        WrappedSlide(
            id="ai_ml",
            type="ai_ml",
            title="AI & ML Activity",
            subtitle="Models, Spaces, and datasets from public AI/ML hubs.",
            available=any(
                c["platform"] in {"huggingface", "kaggle"}
                and c.get("events_captured", 0) > 0
                for c in analytics.coverage
            ),
            data={},
        ),
        WrappedSlide(
            id="community",
            type="community",
            title=(
                f"You published {articles} technical articles."
                if articles is not None
                else "Developer Community"
            ),
            subtitle="Public technical writing and community contributions.",
            available=articles is not None,
            data={"articles_published": articles},
        ),
        WrappedSlide(
            id="achievements",
            type="achievements",
            title="Milestones Unlocked",
            subtitle=f"{len(analytics.achievements)} achievements earned in {year}.",
            available=bool(analytics.achievements),
            data={"achievements": analytics.achievements},
        ),
        WrappedSlide(
            id="personality",
            type="personality",
            title=f"You are {analytics.developer_personality['title']}.",
            subtitle=analytics.developer_personality.get("reason"),
            available=True,
            data={"personality": analytics.developer_personality},
        ),
        WrappedSlide(
            id="final_recap",
            type="final_recap",
            title=f"This was your TechRap {year}.",
            subtitle="Share your developer year or export your recap card.",
            available=True,
            data={
                "year": year,
                "summary": summary,
                "top_language": (
                    analytics.top_languages[0]["language"]
                    if analytics.top_languages
                    else None
                ),
                "personality": analytics.developer_personality["title"],
                "data_completeness": analytics.data_completeness,
            },
        ),
    ]
    return [s.model_dump() for s in slides]
