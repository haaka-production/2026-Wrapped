"""Dynamic platform registry for public-data-only TechRap integrations."""

from techrap.integrations.base import PlatformAdapter, PlatformCapability
from techrap.integrations.codeforces.adapter import CodeforcesAdapter
from techrap.integrations.devto.adapter import DevToAdapter
from techrap.integrations.geeksforgeeks.adapter import GeeksForGeeksAdapter
from techrap.integrations.github.adapter import GitHubAdapter
from techrap.integrations.huggingface.adapter import HuggingFaceAdapter
from techrap.integrations.kaggle.adapter import KaggleAdapter
from techrap.integrations.leetcode.adapter import LeetCodeAdapter
from techrap.integrations.npm.adapter import NpmAdapter
from techrap.integrations.stackoverflow.adapter import StackOverflowAdapter

# Only public-data-capable integrations are registered in the public catalog.
PLATFORMS: dict[str, type[PlatformAdapter]] = {
    "github": GitHubAdapter,
    "leetcode": LeetCodeAdapter,
    "geeksforgeeks": GeeksForGeeksAdapter,
    "codeforces": CodeforcesAdapter,
    "huggingface": HuggingFaceAdapter,
    "kaggle": KaggleAdapter,
    "stackoverflow": StackOverflowAdapter,
    "devto": DevToAdapter,
    "npm": NpmAdapter,
}


def list_platform_capabilities() -> list[PlatformCapability]:
    """Return capability declarations for all registered public platforms."""
    return [adapter_cls.capability for adapter_cls in PLATFORMS.values()]


def get_adapter(
    platform_id: str, credentials: dict[str, object] | None = None
) -> PlatformAdapter:
    """Instantiate an adapter by platform ID or raise KeyError."""
    adapter_cls = PLATFORMS.get(platform_id.lower())
    if adapter_cls is None:
        raise KeyError(f"Unsupported platform: {platform_id}")
    return adapter_cls(credentials=credentials)
