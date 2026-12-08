"""Application settings loaded from environment variables / .env
(handbook module 10)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Notes API"
    database_url: str = "sqlite:///./notes.db"
    # Development default (>=32 bytes for HS256) — override in production:
    # generate a real key with: openssl rand -hex 32
    secret_key: str = "dev-only-secret-change-me-0123456789abcdef"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()
