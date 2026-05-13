"""Application configuration loaded from environment."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for API, storage, and integrations."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = ""
    pinecone_api_key: str = ""
    pinecone_index_name: str = "cortexflow-notes"
    pinecone_environment: str = "us-east-1"

    storage_backend: Literal["sqlite", "dynamodb"] = "sqlite"
    sqlite_path: str = "./cortexflow.db"
    dynamo_table_name: str = "cortexflow"

    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:5173"

    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""

    return Settings()
