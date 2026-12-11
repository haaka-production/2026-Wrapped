"""Runnable uvicorn entrypoint for the TechRap 2026 interactive test harness."""

from contextlib import ExitStack

import uvicorn

from techrap.harness.mocks import build_harness_app, install_harness_mocks


def main() -> None:
    """Start the local TechRap 2026 harness API server on port 8000."""
    with ExitStack() as stack:
        install_harness_mocks(stack)
        app = build_harness_app()
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")


if __name__ == "__main__":
    main()
