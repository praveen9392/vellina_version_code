"""Application configuration using Pydantic Settings.

This module centralizes all environment-based configuration, making it easy
to manage secrets and settings without hardcoding values.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All application settings loaded from environment variables.

    Attributes:
        PROJECT_NAME: Human-readable name shown in OpenAPI docs.
        VERSION: Application version string.
        DEBUG: Toggle debug mode (disable in production).
        DATABASE_URL: Full PostgreSQL connection URI.
        SECRET_KEY: HMAC secret used for signing JWT tokens.
        ALGORITHM: JWT signing algorithm (HS256 recommended).
        ACCESS_TOKEN_EXPIRE_MINUTES: Token lifetime in minutes.
        ADMIN_EMAIL: Seed admin email address.
        ADMIN_PASSWORD: Seed admin plaintext password (hashed on seed).
        ADMIN_NAME: Display name for the seed admin user.
    """

    PROJECT_NAME: str = "Narendra Software Solutions API"
    VERSION: str = "1.0.0"
    DEBUG: bool = False

    DATABASE_URL: str

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    ADMIN_EMAIL: str = "admin@narendra.com"
    ADMIN_PASSWORD: str = "Admin@123"
    ADMIN_NAME: str = "Narendra Admin"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache
def get_settings() -> Settings:
    """Return a cached singleton instance of Settings.

    Uses ``lru_cache`` so the .env file is parsed only once, keeping
    startup performance optimal.

    Returns:
        A fully validated ``Settings`` instance.
    """
    return Settings()


# Module-level singleton – import this throughout the application.
settings: Settings = get_settings()
