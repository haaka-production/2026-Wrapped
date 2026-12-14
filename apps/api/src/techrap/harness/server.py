"""Runnable uvicorn entrypoint for the TechRap 2026 interactive harness.

By default the harness uses an in-memory database (no MongoDB/Redis needed) but
queries the REAL public provider APIs (GitHub, LeetCode, ...), so searching your
own username returns your own data.

Set ``HARNESS_MOCK_PROVIDERS=1`` for the deterministic offline demo data
(always returns the fake ``ada-dev`` profile).
"""

import os
from contextlib import ExitStack

import uvicorn

from techrap.harness.mocks import build_harness_app, install_harness_mocks


def main() -> None:
    """Start the local TechRap 2026 harness API server on port 8000."""
    with ExitStack() as stack:
        if os.getenv("HARNESS_MOCK_PROVIDERS", "").lower() in {"1", "true", "yes"}:
            install_harness_mocks(stack)
        app = build_harness_app()
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")


if __name__ == "__main__":
    main()
