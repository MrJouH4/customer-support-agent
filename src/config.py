"""Application settings loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the API, database, and language model."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Customer Support Agent"
    environment: str = "development"
    database_url: str = "postgresql+asyncpg://support:support@localhost:5433/support"
    gemini_api_key: str | None = None
    model_provider: str = "google_genai"
    model_name: str = "gemini-3.5-flash-lite"
    embedding_provider: str = "ollama"
    embedding_model: str = "bge-m3"
    chroma_persist_directory: str = "./.chroma"
    policy_collection: str = "support_policies"


@lru_cache
def get_settings() -> Settings:
    """Return one cached settings instance for the process."""
    return Settings()
