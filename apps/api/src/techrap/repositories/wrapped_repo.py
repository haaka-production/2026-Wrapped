"""Repository for `wrapped_sessions` collection."""

from datetime import datetime
from typing import Any

from pymongo.asynchronous.database import AsyncDatabase

from techrap.models import utc_now
from techrap.models.wrapped import WrappedSessionDocument


class WrappedRepository:
    """Data access for generated Wrapped story sessions and share tokens."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col = db["wrapped_sessions"]

    async def find_by_session_and_year(
        self, session_id: str, year: int
    ) -> dict[str, Any] | None:
        """Find a session's Wrapped recap for a given year."""
        doc = await self._col.find_one({"session_id": session_id, "year": year})
        return dict(doc) if doc else None

    async def find_by_share_token_hash(
        self, share_token_hash: str
    ) -> dict[str, Any] | None:
        """Find an active, non-revoked, unexpired public Wrapped recap by token hash."""
        doc = await self._col.find_one(
            {
                "share_token_hash": share_token_hash,
                "visibility": "public",
                "share_revoked": False,
            }
        )
        if not doc:
            return None
        expires_at = doc.get("share_expires_at")
        if isinstance(expires_at, datetime) and expires_at <= utc_now():
            return None
        return dict(doc)

    async def upsert_session(self, doc: WrappedSessionDocument) -> dict[str, Any]:
        """Insert or update a session's Wrapped recap, preserving share state."""
        existing = await self.find_by_session_and_year(doc.session_id, doc.year)
        payload = doc.model_dump()
        if existing:
            payload["visibility"] = existing.get("visibility", "private")
            payload["slug"] = existing.get("slug", doc.slug)
            payload["share_token_hash"] = existing.get("share_token_hash")
            payload["share_expires_at"] = existing.get("share_expires_at")
            payload["share_revoked"] = existing.get("share_revoked", False)
            await self._col.update_one({"_id": existing["_id"]}, {"$set": payload})
            payload["_id"] = existing["_id"]
            return payload

        res = await self._col.insert_one(payload)
        payload["_id"] = res.inserted_id
        return payload

    async def set_share_token(
        self,
        *,
        session_id: str,
        year: int,
        share_token_hash: str,
        share_expires_at: datetime,
    ) -> dict[str, Any] | None:
        """Enable public sharing with a hashed random share token."""
        doc = await self._col.find_one_and_update(
            {"session_id": session_id, "year": year},
            {
                "$set": {
                    "visibility": "public",
                    "share_token_hash": share_token_hash,
                    "share_expires_at": share_expires_at,
                    "share_revoked": False,
                }
            },
            return_document=True,
        )
        return dict(doc) if doc else None

    async def revoke_share_token(
        self, session_id: str, year: int
    ) -> dict[str, Any] | None:
        """Revoke public sharing for a Wrapped recap."""
        doc = await self._col.find_one_and_update(
            {"session_id": session_id, "year": year},
            {
                "$set": {
                    "visibility": "private",
                    "share_token_hash": None,
                    "share_revoked": True,
                }
            },
            return_document=True,
        )
        return dict(doc) if doc else None

    async def update_visibility(
        self, session_id: str, year: int, visibility: str
    ) -> dict[str, Any] | None:
        """Update public/private visibility on a Wrapped session."""
        doc = await self._col.find_one_and_update(
            {"session_id": session_id, "year": year},
            {"$set": {"visibility": visibility}},
            return_document=True,
        )
        return dict(doc) if doc else None
