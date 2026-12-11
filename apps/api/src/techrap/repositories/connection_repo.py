"""Repository for `platform_connections` collection (public profile references)."""

from typing import Any

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase

from techrap.models.connection import PlatformConnectionDocument


class ConnectionRepository:
    """Data access methods for session-scoped public platform profile references."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._db = db
        self._col = db["platform_connections"]

    async def list_by_session(self, session_id: str) -> list[dict[str, Any]]:
        """List all public profile references belonging to an anonymous session."""
        cursor = self._col.find({"session_id": session_id})
        return [dict(doc) async for doc in cursor]

    async def find_by_id_and_session(
        self, connection_id: str, session_id: str
    ) -> dict[str, Any] | None:
        """Fetch a profile reference verifying anonymous session ownership."""
        if not ObjectId.is_valid(connection_id):
            return None
        doc = await self._col.find_one(
            {"_id": ObjectId(connection_id), "session_id": session_id}
        )
        return dict(doc) if doc else None

    async def upsert_connection(
        self, conn: PlatformConnectionDocument
    ) -> dict[str, Any]:
        """Insert or update a session's public profile reference."""
        existing = await self._col.find_one(
            {
                "session_id": conn.session_id,
                "platform": conn.platform,
                "username": conn.username,
            }
        )
        payload = conn.model_dump()
        if existing:
            await self._col.update_one(
                {"_id": existing["_id"]},
                {"$set": payload},
            )
            payload["_id"] = existing["_id"]
            return payload

        result = await self._col.insert_one(payload)
        payload["_id"] = result.inserted_id
        return payload

    async def delete_connection_and_data(
        self, connection_id: str, session_id: str
    ) -> dict[str, Any] | None:
        """Delete a profile reference and associated raw/normalized platform data."""
        existing = await self.find_by_id_and_session(connection_id, session_id)
        if not existing:
            return None

        oid = ObjectId(connection_id)
        await self._db["raw_platform_data"].delete_many(
            {"session_id": session_id, "connection_id": connection_id}
        )
        await self._db["platform_sync_jobs"].delete_many(
            {"session_id": session_id, "connection_id": connection_id}
        )
        await self._col.delete_one({"_id": oid, "session_id": session_id})

        remaining = await self._col.find_one(
            {"session_id": session_id, "platform": existing["platform"]}
        )
        if not remaining:
            await self._db["activity_events"].delete_many(
                {"session_id": session_id, "platform": existing["platform"]}
            )
            await self._db["metric_snapshots"].delete_many(
                {"session_id": session_id, "platform": existing["platform"]}
            )

        return existing
