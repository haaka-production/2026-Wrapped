"""Repository for `anonymous_sessions` collection."""

from typing import Any

from pymongo.asynchronous.database import AsyncDatabase

from techrap.models import utc_now
from techrap.models.session import AnonymousSessionDocument


class AnonymousSessionRepository:
    """Data access methods for temporary anonymous sessions."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col = db["anonymous_sessions"]

    async def create(self, doc: AnonymousSessionDocument) -> dict[str, Any]:
        """Persist a new anonymous session document."""
        payload = doc.model_dump()
        res = await self._col.insert_one(payload)
        payload["_id"] = res.inserted_id
        return payload

    async def find_active_by_hash(self, session_hash: str) -> dict[str, Any] | None:
        """Find an active, unexpired anonymous session by hashed secret."""
        doc = await self._col.find_one(
            {
                "session_hash": session_hash,
                "status": "active",
                "expires_at": {"$gt": utc_now()},
            }
        )
        return dict(doc) if doc else None

    async def touch_last_active(self, session_hash: str) -> None:
        """Update `last_active_at` timestamp on an active session."""
        await self._col.update_one(
            {"session_hash": session_hash, "status": "active"},
            {"$set": {"last_active_at": utc_now()}},
        )

    async def revoke_by_hash(self, session_hash: str) -> bool:
        """Revoke an anonymous session by hashed secret."""
        existing = await self._col.find_one({"session_hash": session_hash})
        if not existing:
            return False
        await self._col.update_one(
            {"session_hash": session_hash},
            {"$set": {"status": "revoked"}},
        )
        return True
