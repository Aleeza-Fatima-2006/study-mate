"""Application settings. Single source of truth for configuration.

All config comes from environment variables (or the repo-root .env). Never read
os.environ directly elsewhere; inject `Settings` via `get_settings()`.
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

Effort = Literal["low", "medium", "high", "xhigh", "max"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- App ---
    app_name: str = "Study Mate API"
    environment: Literal["local", "test", "staging", "production"] = "local"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = ["http://localhost:3000"]

    # --- Database ---
    database_url: str = "postgresql+asyncpg://studymate:studymate@localhost:5433/studymate"
    db_echo: bool = False

    # --- LLM (Claude) ---
    # Credentials are resolved by the Anthropic SDK itself (ANTHROPIC_API_KEY or
    # an `ant auth login` profile). Do not add the key here.
    anthropic_model: str = "claude-opus-5-5"
    anthropic_effort: Effort = "medium"
    llm_max_tokens: int = 64000

    # --- RAG ---
    embedding_provider: Literal["fake"] = "fake"  # extend when ADR-0004 is decided
    embedding_dim: int = 1024  # must match the vector column (migration 0001)
    rag_chunk_size: int = 1000
    rag_chunk_overlap: int = 150
    rag_top_k: int = 6


@lru_cache
def get_settings() -> Settings:
    return Settings()
