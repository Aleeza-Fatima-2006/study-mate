"""Application settings. Single source of truth for configuration.

All config comes from environment variables (or the repo-root .env). Never read
os.environ directly elsewhere; inject `Settings` via `get_settings()`.
"""

import secrets
from functools import lru_cache
from typing import Literal, Self

from pydantic import SecretStr, model_validator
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

    # --- Auth (ADR-0006) ---
    # Signs login tokens. Required outside local/test; set it in .env so logins survive restarts.
    auth_secret_key: SecretStr | None = None
    auth_token_expire_minutes: int = 7 * 24 * 60  # 7 days
    auth_cookie_name: str = "studymate_session"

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

    # --- Uploads (ADR-0007) ---
    upload_max_bytes: int = 10 * 1024 * 1024  # 10 MB per file

    # --- Chat ---
    # How many earlier messages of a subject's chat are sent to Claude with a new question
    # (so follow-ups work). More = better memory, but more input tokens per question.
    chat_history_messages: int = 10

    @model_validator(mode="after")
    def _require_auth_secret(self) -> Self:
        if self.auth_secret_key is None:
            if self.environment in ("staging", "production"):
                raise ValueError("AUTH_SECRET_KEY must be set outside local/test")
            # Local/test fallback: random per process, so restarting the server logs everyone out.
            self.auth_secret_key = SecretStr(secrets.token_urlsafe(32))
        return self

    @property
    def auth_cookie_secure(self) -> bool:
        """Send the session cookie only over HTTPS, except in local/test (plain http)."""
        return self.environment in ("staging", "production")


@lru_cache
def get_settings() -> Settings:
    return Settings()
