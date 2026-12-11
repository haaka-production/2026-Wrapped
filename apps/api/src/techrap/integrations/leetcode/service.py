"""Reusable service for collecting LeetCode language-wise & lifetime stats."""

from techrap.integrations.leetcode.client import LeetCodeClient
from techrap.integrations.leetcode.normalizer import build_leetcode_normalized_stats
from techrap.integrations.leetcode.schemas import LeetCodeNormalizedStats


async def collect_leetcode_stats(
    username: str,
    *,
    include_raw: bool = True,
    client: LeetCodeClient | None = None,
) -> LeetCodeNormalizedStats:
    """Fetch and normalize public LeetCode statistics for any username."""
    lc_client = client or LeetCodeClient()
    raw_payload = await lc_client.get_user_profile(username)
    return build_leetcode_normalized_stats(raw_payload, include_raw=include_raw)
