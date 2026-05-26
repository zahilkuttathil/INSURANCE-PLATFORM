"""Application configuration loaded from environment variables.

Everything that varies between dev / test / prod is loaded here so we never
hardcode secrets or endpoints in code.
"""

from __future__ import annotations

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Pydantic v2 settings. Reads `.env` then process env vars."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_env: str = Field(default="development", alias="APP_ENV")
    app_debug: bool = Field(default=False, alias="APP_DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    api_title: str = "Insurance Domain FSI Platform API"
    api_version: str = "2.0.0-phase2"

    # Server
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # Database
    database_url: str = Field(
        default="sqlite+aiosqlite:///./insurance_fsi.db",
        alias="DATABASE_URL",
    )
    database_echo: bool = Field(default=False, alias="DATABASE_ECHO")

    # Cosmos
    cosmos_url: Optional[str] = Field(default=None, alias="COSMOS_URL")
    cosmos_key: Optional[str] = Field(default=None, alias="COSMOS_KEY")
    cosmos_database: str = Field(default="insurance-claims", alias="COSMOS_DATABASE")
    cosmos_container: str = Field(default="claim-documents", alias="COSMOS_CONTAINER")

    # JWT
    jwt_secret: str = Field(default="dev-insecure-change-me", alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_issuer: str = Field(default="insurance-fsi-platform", alias="JWT_ISSUER")
    jwt_audience: str = Field(default="insurance-fsi-api", alias="JWT_AUDIENCE")
    jwt_expiry_minutes: int = Field(default=60, alias="JWT_EXPIRY_MINUTES")

    # Azure
    azure_tenant_id: Optional[str] = Field(default=None, alias="AZURE_TENANT_ID")
    azure_client_id: Optional[str] = Field(default=None, alias="AZURE_CLIENT_ID")
    azure_key_vault_url: Optional[str] = Field(default=None, alias="AZURE_KEY_VAULT_URL")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached settings accessor (single instance per process)."""
    return Settings()
