"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized application settings."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_name: str = "TechRap 2026 API"
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=False, alias="DEBUG")

    # Database
    mongodb_uri: str = Field(default="mongodb://localhost:27017", alias="MONGODB_URI")
    mongodb_db: str = Field(default="techrap", alias="MONGODB_DB")

    # Redis / Celery
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")

    # Security (Anonymous sessions & share-token signing)
    session_secret: str = Field(default="dev-session-secret", alias="SESSION_SECRET")
    csrf_secret: str = Field(default="dev-csrf-secret", alias="CSRF_SECRET")

    # URLs & CORS
    frontend_url: str = Field(default="http://localhost:3000", alias="FRONTEND_URL")
    api_base_url: str = Field(default="http://localhost:8000", alias="API_BASE_URL")
    cors_origins: str = Field(default="http://localhost:3000", alias="CORS_ORIGINS")

    # Observability
    sentry_dsn: str = Field(default="", alias="SENTRY_DSN")

    # MCP Server
    mcp_server_url: str = Field(
        default="http://127.0.0.1:8100/mcp", alias="MCP_SERVER_URL"
    )
    mcp_timeout_seconds: float = Field(default=20.0, alias="MCP_TIMEOUT_SECONDS")

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a clean list."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
