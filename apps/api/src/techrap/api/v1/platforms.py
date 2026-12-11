"""Platforms discovery endpoint."""

from fastapi import APIRouter
from pydantic import BaseModel

from techrap.mcp.schemas import MCPPlatformCatalogEntry
from techrap.mcp.tool_registry import list_mcp_catalog

router = APIRouter(prefix="/platforms", tags=["platforms"])


class PublicPlatformCatalogResponse(BaseModel):
    """Response for GET /api/v1/platforms."""

    platforms: list[MCPPlatformCatalogEntry]


@router.get(
    "",
    response_model=PublicPlatformCatalogResponse,
    summary="List supported public-data platforms and capability metadata",
)
async def list_platforms() -> PublicPlatformCatalogResponse:
    """Return all public-data platform integrations and their capabilities."""
    return PublicPlatformCatalogResponse(platforms=list_mcp_catalog())
