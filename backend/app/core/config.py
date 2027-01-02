"""Application settings. Single source of truth for configuration.

All config comes from environment variables (or the repo-root .env). Never read
os.environ directly elsewhere; inject `Settings` via `get_settings()`.
"""

import secrets
from functools import lru_cache
from typing import Literal, Self
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

Effort = Literal["low", "medium", "high", "xhigh", "max"]

# libpq URL options that asyncpg doesn't accept as keywords (it raises TypeError on them).
_LIBPQ_ONLY_OPTIONS = {"channel_binding"}


def asyncpg_url(url: str) -> str:
    """Accept a connection string as hosting providers show it (e.g. Neon's
    `postgresql://...?sslmode=require&channel_binding=require`) and return the form SQLAlchemy's
    asyncpg driver understands: `postgresql+asyncpg://...?ssl=require`.

    The connection stays encrypted: `sslmode=require` becomes asyncpg's `ssl=require`."""
    parts = urlsplit(url.strip())
    scheme = parts.scheme
    if scheme in ("postgres", "postgresql", "postgresql+psycopg", "postgresql+psycopg2"):
        scheme = "postgresql+asyncpg"
    query = []
    for key, value in parse_qsl(parts.query, keep_blank_values=True):
        if key in _LIBPQ_ONLY_OPTIONS:
            continue
        query.append(("ssl" if key == "sslmode" else key, value))
    return urlunsplit((scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))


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

    @field_validator("database_url")
    @classmethod
    def _normalise_database_url(cls, value: str) -> str:
        return asyncpg_url(value)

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
    embedding_provider: Literal["fake"] = "fake"  # "voyage" arrives in Phase 3 (ADR-0008)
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
        # An empty `AUTH_SECRET_KEY=` line (as copied from .env.example) counts as unset.
        if self.auth_secret_key is None or not self.auth_secret_key.get_secret_value().strip():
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
