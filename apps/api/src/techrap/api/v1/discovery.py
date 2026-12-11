"""Public profile discovery endpoint."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from techrap.auth.dependencies import get_current_session, verify_csrf
from techrap.core.config import get_settings
from techrap.mcp.schemas import DiscoveredProfile
from techrap.services.discovery_service import DiscoveryService

router = APIRouter(prefix="/discovery", tags=["discovery"])


class DiscoveryRequest(BaseModel):
    """Payload for POST /api/v1/discovery."""

    platform: str = Field(default="github", min_length=2, max_length=32)
    username_or_url: str = Field(..., min_length=1, max_length=500)


class DiscoveryResponse(BaseModel):
    """Discovered public developer profiles."""

    status: str
    source_platform: str
    source_username: str | None = None
    profiles: list[DiscoveredProfile] = Field(default_factory=list)
    error: str | None = None


@router.post(
    "",
    response_model=DiscoveryResponse,
    dependencies=[Depends(verify_csrf)],
    summary="Discover linked public developer profiles via MCP",
)
async def discover_profiles(
    payload: DiscoveryRequest,
    _session: dict[str, Any] = Depends(get_current_session),
) -> DiscoveryResponse:
    """Discover reliably linked public profiles from a GitHub username/URL."""
    service = DiscoveryService(get_settings())
    result = await service.discover(payload.platform, payload.username_or_url)
    if result.get("status") == "invalid_input":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(result.get("error") or "Invalid profile input."),
        )
    return DiscoveryResponse(
        status=str(result.get("status", "success")),
        source_platform=str(result.get("source_platform", payload.platform)),
        source_username=result.get("source_username"),
        profiles=[DiscoveredProfile(**p) for p in (result.get("profiles") or [])],
        error=result.get("error"),
    )
