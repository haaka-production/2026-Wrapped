"""Public-data-only MCP tool registry, SSRF/rate-limit guards, and discovery."""

import re
import time
from collections import defaultdict, deque
from typing import Any
from urllib.parse import urlparse

from techrap.core.cache import PublicDataCache
from techrap.core.config import get_settings
from techrap.core.ssrf import SSRFError, validate_profile_url
from techrap.integrations.base import PlatformAdapter
from techrap.integrations.codeforces.adapter import CodeforcesAdapter
from techrap.integrations.devto.adapter import DevToAdapter
from techrap.integrations.geeksforgeeks.adapter import GeeksForGeeksAdapter
from techrap.integrations.github.adapter import GitHubAdapter
from techrap.integrations.huggingface.adapter import HuggingFaceAdapter
from techrap.integrations.kaggle.adapter import KaggleAdapter
from techrap.integrations.leetcode.adapter import LeetCodeAdapter
from techrap.integrations.npm.adapter import NpmAdapter
from techrap.integrations.stackoverflow.adapter import StackOverflowAdapter
from techrap.mcp.schemas import (
    DiscoveredProfile,
    MCPCoverage,
    MCPPlatformCatalogEntry,
    MCPToolResponse,
    MCPToolStatus,
)

# Only working public-data-only integrations are registered as MCP platform tools.
PUBLIC_MCP_ADAPTERS: dict[str, type[PlatformAdapter]] = {
    "github": GitHubAdapter,
    "codeforces": CodeforcesAdapter,
    "leetcode": LeetCodeAdapter,
    "geeksforgeeks": GeeksForGeeksAdapter,
    "devto": DevToAdapter,
    "huggingface": HuggingFaceAdapter,
    "stackoverflow": StackOverflowAdapter,
    "npm": NpmAdapter,
    "kaggle": KaggleAdapter,
}

USERNAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$")

# Simple per-platform outbound rate limiter (calls per 60s window)
_PLATFORM_RATE_LIMITS: dict[str, int] = {
    "github": 30,
    "codeforces": 20,
    "leetcode": 20,
    "stackoverflow": 20,
    "devto": 30,
    "huggingface": 30,
    "npm": 30,
    "geeksforgeeks": 20,
    "kaggle": 20,
}
_PLATFORM_HITS: dict[str, deque[float]] = defaultdict(deque)

# Patterns for reliable public profile discovery from bio/blog URLs
_DISCOVERY_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "leetcode",
        re.compile(r"https?://(?:www\.)?leetcode\.com/(?:u/)?([A-Za-z0-9_-]+)/?"),
        "https://leetcode.com/u/{u}/",
    ),
    (
        "codeforces",
        re.compile(r"https?://(?:www\.)?codeforces\.com/profile/([A-Za-z0-9_.-]+)/?"),
        "https://codeforces.com/profile/{u}",
    ),
    (
        "devto",
        re.compile(r"https?://(?:www\.)?dev\.to/([A-Za-z0-9_-]+)/?"),
        "https://dev.to/{u}",
    ),
    (
        "huggingface",
        re.compile(r"https?://(?:www\.)?huggingface\.co/([A-Za-z0-9_-]+)/?"),
        "https://huggingface.co/{u}",
    ),
    (
        "stackoverflow",
        re.compile(r"https?://(?:www\.)?stackoverflow\.com/users/([0-9]+)(?:/[^\s]*)?"),
        "https://stackoverflow.com/users/{u}",
    ),
    (
        "kaggle",
        re.compile(r"https?://(?:www\.)?kaggle\.com/([A-Za-z0-9_-]+)/?"),
        "https://www.kaggle.com/{u}",
    ),
    (
        "geeksforgeeks",
        re.compile(
            r"https?://(?:www\.|auth\.)?geeksforgeeks\.org/user/([A-Za-z0-9_.-]+)/?"
        ),
        "https://www.geeksforgeeks.org/user/{u}/",
    ),
)


def _check_platform_rate_limit(platform_id: str) -> bool:
    """Return True if under per-platform rate limit, False if exceeded."""
    limit = _PLATFORM_RATE_LIMITS.get(platform_id, 20)
    now = time.monotonic()
    bucket = _PLATFORM_HITS[platform_id]
    while bucket and bucket[0] < now - 60.0:
        bucket.popleft()
    if len(bucket) >= limit:
        return False
    bucket.append(now)
    return True


def list_mcp_catalog() -> list[MCPPlatformCatalogEntry]:
    """Return explicit capability metadata for public MCP platforms."""
    entries: list[MCPPlatformCatalogEntry] = []
    for pid, adapter_cls in PUBLIC_MCP_ADAPTERS.items():
        cap = adapter_cls.capability
        status = (
            "partial" if pid in {"github", "geeksforgeeks", "kaggle"} else "working"
        )
        entries.append(
            MCPPlatformCatalogEntry(
                id=cap.id,
                name=cap.name,
                category=cap.category,
                website=cap.website,
                public_profile_supported=True,
                public_api_available=cap.integration_level.value
                in {"official_api", "public_profile"},
                supported_metrics=list(cap.supported_metrics),
                historical_coverage=cap.historical_coverage.value,
                profile_discovery_supported=(pid == "github"),
                implementation_status=status,
                limitations=cap.limitations,
            )
        )
    return entries


def validate_public_target(
    platform: str, username_or_url: str
) -> tuple[str, str, str | None]:
    """Validate platform, username, and optional profile URL against SSRF rules.

    Returns `(platform_id, extracted_username, validated_profile_url)`.
    """
    pid = platform.strip().lower()
    adapter_cls = PUBLIC_MCP_ADAPTERS.get(pid)
    if not adapter_cls:
        raise ValueError(f"Platform '{platform}' is not supported by TechRap MCP.")

    raw = username_or_url.strip()
    if not raw:
        raise ValueError("Username or profile URL is required.")

    if raw.startswith("http://") or raw.startswith("https://"):
        allowed = set(adapter_cls.capability.allowed_hosts) or None
        validated_url = validate_profile_url(
            raw, allowed_hosts=allowed, resolve_dns=False
        )
        parts = [p for p in urlparse(validated_url).path.split("/") if p]
        if not parts:
            raise ValueError("Profile URL does not contain a username.")
        extracted = parts[-1]
        if pid == "stackoverflow":
            for seg in parts:
                if seg.isdigit():
                    extracted = seg
                    break
        return pid, extracted, validated_url

    if not USERNAME_RE.match(raw):
        raise ValueError("Invalid public username format.")
    return pid, raw, None


def extract_discovered_profiles_from_text(
    *texts: str | None,
) -> list[DiscoveredProfile]:
    """Extract reliably linked public developer profiles from text/URLs."""
    found: dict[tuple[str, str], DiscoveredProfile] = {}
    combined = "\n".join(t for t in texts if t)
    for platform, pattern, template in _DISCOVERY_PATTERNS:
        for match in pattern.finditer(combined):
            username = match.group(1)
            key = (platform, username.lower())
            if key not in found:
                found[key] = DiscoveredProfile(
                    platform=platform,
                    username=username,
                    profile_url=template.format(u=username),
                    evidence="public_profile_link",
                )
    return list(found.values())


async def invoke_public_platform_fetch(
    platform: str,
    username_or_url: str,
    year: int = 2026,
    *,
    mode: str = "activity",
) -> MCPToolResponse:
    """Safely invoke a public-data adapter and return a standardized MCPToolResponse."""
    start_date = f"{year}-01-01"
    end_date = f"{year}-12-31"

    try:
        pid, username, validated_url = validate_public_target(platform, username_or_url)
    except (ValueError, SSRFError) as exc:
        return MCPToolResponse(
            platform=platform.lower(),
            username=username_or_url,
            year=year,
            coverage=MCPCoverage(
                start_date=start_date,
                end_date=end_date,
                completeness="unavailable",
            ),
            status=MCPToolStatus.INVALID_INPUT,
            error_message=str(exc),
        )

    if not _check_platform_rate_limit(pid):
        return MCPToolResponse(
            platform=pid,
            username=username,
            profile_url=validated_url,
            year=year,
            coverage=MCPCoverage(
                start_date=start_date,
                end_date=end_date,
                completeness="unavailable",
            ),
            status=MCPToolStatus.RATE_LIMITED,
            error_message=f"Rate limit reached for {pid}. Please retry later.",
        )

    adapter_cls = PUBLIC_MCP_ADAPTERS[pid]
    adapter = adapter_cls()
    creds: dict[str, Any] = {"username": username}
    if validated_url:
        creds["profile_url"] = validated_url

    try:
        cache = PublicDataCache(get_settings().redis_url)
        if mode == "activity":
            cached = await cache.get(pid, username, year)
            if cached is not None:
                return MCPToolResponse.model_validate(cached)

        meta = await adapter.connect(creds)
        profile_url = str(meta.get("profile_url") or validated_url or "") or None
        canonical_username = str(meta.get("username") or username)

        if mode == "profile":
            profile_data = await adapter.fetch_profile()
            return MCPToolResponse(
                platform=pid,
                username=canonical_username,
                profile_url=profile_url,
                year=year,
                data={"profile": profile_data},
                metrics={},
                data_sources=[f"{pid}:public_profile"],
                coverage=MCPCoverage(
                    start_date=start_date,
                    end_date=end_date,
                    completeness=adapter_cls.capability.historical_coverage.value,
                ),
                status=MCPToolStatus.SUCCESS,
            )

        raw_items = await adapter.fetch_activity(start_date, end_date)
        normalized = await adapter.normalize(raw_items)
        events = normalized.get("events", [])
        snapshots = normalized.get("snapshots", [])

        completeness = (
            "partial"
            if pid == "github"
            else adapter_cls.capability.historical_coverage.value
        )
        status = (
            MCPToolStatus.PARTIAL
            if completeness in {"partial", "lifetime_only", "current_only"}
            else MCPToolStatus.SUCCESS
        )
        response_obj = MCPToolResponse(
            platform=pid,
            username=canonical_username,
            profile_url=profile_url,
            year=year,
            data={"events": events, "snapshots": snapshots},
            metrics={
                "events_count": len(events),
                "snapshots_count": len(snapshots),
            },
            data_sources=[f"{pid}:public_api"],
            coverage=MCPCoverage(
                start_date=start_date,
                end_date=end_date,
                completeness=completeness,
            ),
            status=status,
        )
        await cache.set(pid, canonical_username, year, response_obj.model_dump())
        return response_obj
    except Exception as exc:
        msg = str(exc)
        lowered = msg.lower()
        if "404" in lowered or "not found" in lowered:
            err_status = MCPToolStatus.NOT_FOUND
        elif "429" in lowered or "rate limit" in lowered:
            err_status = MCPToolStatus.RATE_LIMITED
        else:
            err_status = MCPToolStatus.UNAVAILABLE

        return MCPToolResponse(
            platform=pid,
            username=username,
            profile_url=validated_url,
            year=year,
            coverage=MCPCoverage(
                start_date=start_date,
                end_date=end_date,
                completeness="unavailable",
            ),
            status=err_status,
            error_message=msg[:250],
        )
