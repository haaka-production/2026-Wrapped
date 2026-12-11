"""MongoDB index definitions for TechRap collections."""

from pymongo import ASCENDING, DESCENDING
from pymongo.asynchronous.database import AsyncDatabase


async def ensure_indexes(db: AsyncDatabase) -> None:
    """Create required indexes across TechRap collections idempotently."""
    # anonymous_sessions (TTL on expires_at)
    await db["anonymous_sessions"].create_index(
        [("session_hash", ASCENDING)], unique=True
    )
    await db["anonymous_sessions"].create_index(
        [("expires_at", ASCENDING)],
        expireAfterSeconds=0,
    )

    # platform_connections (keyed by session_id)
    await db["platform_connections"].create_index(
        [("session_id", ASCENDING), ("platform", ASCENDING), ("username", ASCENDING)]
    )

    # activity_events
    await db["activity_events"].create_index(
        [("session_id", ASCENDING), ("occurred_at", DESCENDING)]
    )
    await db["activity_events"].create_index(
        [("session_id", ASCENDING), ("platform", ASCENDING), ("event_id", ASCENDING)],
        unique=True,
    )

    # metric_snapshots
    await db["metric_snapshots"].create_index(
        [("session_id", ASCENDING), ("platform", ASCENDING), ("period_key", ASCENDING)]
    )

    # yearly_analytics
    await db["yearly_analytics"].create_index(
        [("session_id", ASCENDING), ("year", ASCENDING)],
        unique=True,
    )

    # wrapped_sessions
    await db["wrapped_sessions"].create_index([("slug", ASCENDING)], unique=True)
    await db["wrapped_sessions"].create_index(
        [("share_token_hash", ASCENDING)],
        unique=True,
        partialFilterExpression={"share_token_hash": {"$type": "string"}},
    )

    # raw_platform_data (30-day retention TTL)
    await db["raw_platform_data"].create_index(
        [("fetched_at", ASCENDING)],
        expireAfterSeconds=60 * 60 * 24 * 30,
    )

    # platform_sync_jobs (14-day retention TTL)
    await db["platform_sync_jobs"].create_index(
        [("status", ASCENDING), ("next_run_at", ASCENDING)]
    )
    await db["platform_sync_jobs"].create_index(
        [("created_at", ASCENDING)],
        expireAfterSeconds=60 * 60 * 24 * 14,
    )
