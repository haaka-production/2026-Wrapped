"""Hugging Face PlatformAdapter implementation."""

from typing import Any

from techrap.integrations.base import (
    AuthMethod,
    HistoricalCoverage,
    IntegrationLevel,
    PlatformAdapter,
    PlatformCapability,
)
from techrap.integrations.huggingface.client import HuggingFaceClient
from techrap.integrations.huggingface.normalizer import (
    normalize_huggingface_activity,
)


class HuggingFaceAdapter(PlatformAdapter):
    """Official Hugging Face Hub API integration."""

    capability = PlatformCapability(
        id="huggingface",
        name="Hugging Face",
        category="ai_ml",
        website="https://huggingface.co",
        integration_level=IntegrationLevel.OFFICIAL_API,
        auth_methods=[AuthMethod.PUBLIC_PROFILE],
        supports_manual_linking=True,
        supported_metrics=["models", "spaces", "datasets"],
        historical_coverage=HistoricalCoverage.EVENT_LEVEL,
        rate_limit_info="Hugging Face Hub public API",
        sync_frequency="Daily",
        allowed_hosts=["huggingface.co"],
        limitations="Private models/spaces require authenticated Hub tokens.",
    )

    async def connect(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Link a Hugging Face username."""
        self.credentials = credentials
        username = str(credentials.get("username", "")).strip()
        if not username:
            raise ValueError("Hugging Face username is required.")
        await HuggingFaceClient().get_author_items("models", username)
        return {
            "platform_user_id": username,
            "username": username,
            "profile_url": f"https://huggingface.co/{username}",
        }

    async def fetch_profile(self) -> dict[str, Any]:
        """Return Hugging Face profile summary."""
        username = str(self.credentials["username"])
        return {
            "username": username,
            "profile_url": f"https://huggingface.co/{username}",
        }

    async def fetch_activity(
        self, start_date: str, end_date: str
    ) -> list[dict[str, Any]]:
        """Fetch models, Spaces, and datasets for the author."""
        username = str(self.credentials["username"])
        client = HuggingFaceClient()
        models = await client.get_author_items("models", username)
        spaces = await client.get_author_items("spaces", username)
        datasets = await client.get_author_items("datasets", username)
        return [
            {
                "username": username,
                "start_date": start_date,
                "end_date": end_date,
                "models": models,
                "spaces": spaces,
                "datasets": datasets,
            }
        ]

    async def normalize(self, raw_data: Any) -> dict[str, Any]:
        """Normalize Hugging Face activity."""
        items = raw_data if isinstance(raw_data, list) else [raw_data]
        return normalize_huggingface_activity(items)
