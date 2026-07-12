"""Application configuration.

All settings come from environment variables (or a local .env file).
Secrets are never hardcoded; see .env.example for documentation.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str = "postgresql+psycopg://psi:psi@localhost:5432/psi"

    ai_provider: Literal["mock", "anthropic", "openai"] = "mock"
    anthropic_api_key: str = ""
    openai_api_key: str = ""

    auto_create_tables: bool = True

    # Dimension of the (Phase 2) embedding column; OpenAI text-embedding-3-small
    # and Voyage models fit within 1536.
    embedding_dim: int = 1536


@lru_cache
def get_settings() -> Settings:
    return Settings()
