"""Typed Pydantic schemas for TechRap MCP tool inputs and outputs."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class MCPToolStatus(StrEnum):
    """Explicit outcome states for MCP platform tool calls."""

    SUCCESS = "success"
    PARTIAL = "partial"
    NOT_FOUND = "not_found"
    UNAVAILABLE = "unavailable"
    RATE_LIMITED = "rate_limited"
    INVALID_INPUT = "invalid_input"
    ERROR = "error"


class MCPCoverage(BaseModel):
    """Date range and historical completeness metadata."""

    start_date: str
    end_date: str
    completeness: str  # complete | partial | lifetime_only | current_only | unavailable


class MCPToolResponse(BaseModel):
    """Standardized response envelope returned by every TechRap MCP platform tool."""

    platform: str
    username: str
    profile_url: str | None = None
    year: int
    data: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, Any] = Field(default_factory=dict)
    data_sources: list[str] = Field(default_factory=list)
    coverage: MCPCoverage
    authentication_required: bool = False
    fetched_at: str = Field(default_factory=lambda: datetime.now(UTC).isoformat())
    status: MCPToolStatus = MCPToolStatus.SUCCESS
    error_message: str | None = None


class DiscoveredProfile(BaseModel):
    """Public developer profile discovered from reliable public evidence."""

    platform: str
    username: str
    profile_url: str
    evidence: str


class MCPPlatformCatalogEntry(BaseModel):
    """Public-data capability declaration exposed by MCP discovery tools."""

    id: str
    name: str
    category: str
    website: str
    public_profile_supported: bool
    public_api_available: bool
    supported_metrics: list[str]
    historical_coverage: str
    profile_discovery_supported: bool
    implementation_status: str  # working | partial | unsupported
    limitations: str = ""
