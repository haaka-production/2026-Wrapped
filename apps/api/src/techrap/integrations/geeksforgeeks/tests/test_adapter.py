"""Unit tests for GeeksforGeeks public/manual adapter."""

from techrap.integrations.geeksforgeeks.adapter import GeeksForGeeksAdapter


async def test_geeksforgeeks_manual_linking() -> None:
    """GeeksForGeeksAdapter marks stats as lifetime_total and user-provided."""
    adapter = GeeksForGeeksAdapter()
    meta = await adapter.connect(
        {"username": "gfg_dev", "problems_solved": 180, "coding_score": 520}
    )
    assert meta["username"] == "gfg_dev"
    raw = await adapter.fetch_activity("2026-01-01", "2026-12-31")
    normalized = await adapter.normalize(raw)
    assert normalized["events"] == []
    assert normalized["snapshots"][0]["kind"] == "lifetime_total"
    assert normalized["snapshots"][0]["metrics"]["is_user_provided"] is True
