# Demonstrates: pydantic-settings configuration from environment variables /
# .env file, the cached get_settings dependency, and override-friendly design.
# Requires: pip install pydantic-settings
# Run: uvicorn settings_demo:app --reload  ->  GET /info
# Then set env vars and restart to see values change, e.g. (PowerShell):
#   $env:APP_NAME = "My Custom API"; $env:DEBUG = "true"
#   uvicorn settings_demo:app

from functools import lru_cache
from typing import Annotated

from fastapi import Depends, FastAPI
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Reads from real env vars first, then from a .env file if present.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = "Settings Demo"
    debug: bool = False
    database_url: str = "sqlite:///./app.db"
    # No default -> required. Uncomment to see the app fail fast when unset:
    # secret_key: str


@lru_cache
def get_settings() -> Settings:
    """Cached: the environment is read once per process."""
    return Settings()


SettingsDep = Annotated[Settings, Depends(get_settings)]

app = FastAPI(title=get_settings().app_name)


@app.get("/info")
def info(settings: SettingsDep):
    return {
        "app_name": settings.app_name,
        "debug": settings.debug,
        # Note: never echo real secrets in an endpoint like this!
        "database_url": settings.database_url,
    }
