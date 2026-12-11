"""Root v1 API router."""

from fastapi import APIRouter

from techrap.api.v1.analytics import router as analytics_router
from techrap.api.v1.discovery import router as discovery_router
from techrap.api.v1.health import router as health_router
from techrap.api.v1.imports import router as imports_router
from techrap.api.v1.platforms import router as platforms_router
from techrap.api.v1.profiles import router as profiles_router
from techrap.api.v1.public import router as public_router
from techrap.api.v1.sessions import router as sessions_router
from techrap.api.v1.sync import router as sync_router
from techrap.api.v1.wrapped import router as wrapped_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(health_router)
api_v1_router.include_router(sessions_router)
api_v1_router.include_router(discovery_router)
api_v1_router.include_router(platforms_router)
api_v1_router.include_router(profiles_router)
api_v1_router.include_router(sync_router)
api_v1_router.include_router(analytics_router)
api_v1_router.include_router(imports_router)
api_v1_router.include_router(wrapped_router)
api_v1_router.include_router(public_router)
