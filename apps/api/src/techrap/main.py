"""FastAPI application entrypoint."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from techrap.api.v1.router import api_v1_router
from techrap.core.config import get_settings
from techrap.core.rate_limit import RateLimitMiddleware
from techrap.database.indexes import ensure_indexes
from techrap.database.mongo import mongo_manager

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Manage startup and shutdown resources."""
    mongo_manager.connect()
    try:
        if await mongo_manager.ping():
            await ensure_indexes(mongo_manager.get_database())
    except Exception:
        logger.warning("Skipping MongoDB index initialization at startup.")
    try:
        yield
    finally:
        await mongo_manager.close()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/api/v1/docs",
        openapi_url="/api/v1/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(
        RateLimitMiddleware,
        default_limit=120,
        public_limit=30,
        window_seconds=60,
    )

    app.include_router(api_v1_router)
    return app


app = create_app()
