"""Base interface and capability declarations for all platform adapters."""

from abc import ABC, abstractmethod
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class IntegrationLevel(StrEnum):
    """Classification of how TechRap integrates with a platform."""

    OFFICIAL_API = "official_api"
    OAUTH = "oauth"
    PUBLIC_PROFILE = "public_profile"
    MANUAL_IMPORT = "manual_import"


class HistoricalCoverage(StrEnum):
    """How much historical data a platform exposes."""

    EVENT_LEVEL = "event_level"
    LIFETIME_ONLY = "lifetime_only"
    CURRENT_ONLY = "current_only"
    MIXED = "mixed"


class AuthMethod(StrEnum):
    """Supported credential/linking methods for a platform."""

    OAUTH = "oauth"
    API_KEY = "api_key"
    PUBLIC_PROFILE = "public_profile"
    MANUAL = "manual"


class MetricKind(StrEnum):
    """Distinguishes lifetime counters from annual or period-specific metrics."""

    LIFETIME_TOTAL = "lifetime_total"
    YEARLY_DELTA = "yearly_delta"
    PERIOD_ACTIVITY = "period_activity"
    CAPTURED_TOTAL = "captured_total"


class PlatformCapability(BaseModel):
    """Explicit capability and limitation metadata declared by each adapter."""

    id: str
    name: str
    category: str
    website: str
    integration_level: IntegrationLevel
    auth_methods: list[AuthMethod]
    supports_manual_linking: bool
    supported_metrics: list[str]
    historical_coverage: HistoricalCoverage
    rate_limit_info: str
    sync_frequency: str
    allowed_hosts: list[str] = Field(default_factory=list)
    limitations: str = ""


class NormalizedActivityEvent(BaseModel):
    """Normalized event shape matching `activity_events` collection."""

    platform: str
    event_type: str
    event_id: str
    occurred_at: str
    year: int
    month: int
    metadata: dict[str, Any] = Field(default_factory=dict)
    source_url: str | None = None
    is_verified: bool = True


class NormalizedSnapshotMetric(BaseModel):
    """Normalized snapshot metric carrying an explicit `kind`."""

    platform: str
    period_key: str
    year: int
    kind: MetricKind
    metrics: dict[str, Any]


class PlatformAdapter(ABC):
    """Common interface implemented by every platform integration."""

    capability: PlatformCapability

    def __init__(self, credentials: dict[str, Any] | None = None) -> None:
        self.credentials: dict[str, Any] = credentials or {}

    @abstractmethod
    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Validate credentials/username and return connection metadata."""

    @abstractmethod
    async def fetch_profile(self) -> dict[str, Any]:
        """Fetch raw profile data for the connected account."""

    @abstractmethod
    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch raw activity records within [start_date, end_date]."""

    @abstractmethod
    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize raw platform payloads into `events` and `snapshots`."""
