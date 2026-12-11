"""Service managing public developer profile references for anonymous sessions."""

from typing import Any

from pymongo.asynchronous.database import AsyncDatabase

from techrap.core.config import Settings
from techrap.mcp.tool_registry import validate_public_target
from techrap.models.connection import PlatformConnectionDocument
from techrap.repositories.connection_repo import ConnectionRepository
from techrap.schemas.connection import ProfileLinkRequest, ProfileLinkResponse


def profile_doc_to_response(doc: dict[str, Any]) -> ProfileLinkResponse:
    """Convert a MongoDB `platform_connections` doc to ProfileLinkResponse."""
    return ProfileLinkResponse(
        id=str(doc["_id"]),
        platform=str(doc["platform"]),
        platform_user_id=str(doc["platform_user_id"]),
        username=str(doc["username"]),
        profile_url=doc.get("profile_url"),
        auth_type=str(doc.get("auth_type", "public_profile")),
        connection_status=str(doc.get("connection_status", "connected")),
        connected_at=doc["connected_at"],
        last_synced_at=doc.get("last_synced_at"),
    )


class ConnectionService:
    """Manages session-scoped public developer profile links (no OAuth/tokens)."""

    def __init__(self, db: AsyncDatabase, settings: Settings) -> None:
        self._connections = ConnectionRepository(db)
        self._settings = settings

    async def list_profiles(self, session_id: str) -> list[ProfileLinkResponse]:
        """List all public profile links for an anonymous session."""
        docs = await self._connections.list_by_session(session_id)
        return [profile_doc_to_response(d) for d in docs]

    async def link_profile(
        self, session_id: str, req: ProfileLinkRequest
    ) -> ProfileLinkResponse:
        """Validate public username/URL via SSRF rules and store link."""
        target = (req.profile_url or req.username or "").strip()
        pid, username, validated_url = validate_public_target(req.platform, target)

        doc = PlatformConnectionDocument(
            session_id=session_id,
            platform=pid,
            platform_user_id=username,
            username=username,
            profile_url=validated_url,
            auth_type="public_profile",
            connection_status="connected",
        )
        saved = await self._connections.upsert_connection(doc)
        return profile_doc_to_response(saved)

    async def remove_profile(self, session_id: str, profile_id: str) -> bool:
        """Delete a public profile link and its associated session data."""
        deleted = await self._connections.delete_connection_and_data(
            profile_id, session_id
        )
        return deleted is not None
