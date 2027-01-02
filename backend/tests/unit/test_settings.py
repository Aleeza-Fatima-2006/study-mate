"""Settings parsing: DATABASE_URL pasted as Neon shows it, and an empty AUTH_SECRET_KEY."""

import pytest

from app.core.config import Settings, asyncpg_url


@pytest.mark.parametrize(
    ("pasted", "expected"),
    [
        (
            "postgresql://alex:pw@ep-cool-1234.eu-central-1.aws.neon.tech/neondb"
            "?sslmode=require&channel_binding=require",
            "postgresql+asyncpg://alex:pw@ep-cool-1234.eu-central-1.aws.neon.tech/neondb"
            "?ssl=require",
        ),
        ("postgres://u:p@host:5432/db", "postgresql+asyncpg://u:p@host:5432/db"),
        (
            "postgresql+asyncpg://studymate:studymate@localhost:5433/studymate",
            "postgresql+asyncpg://studymate:studymate@localhost:5433/studymate",
        ),
        ("  postgresql://u:p@h/db?ssl=require  ", "postgresql+asyncpg://u:p@h/db?ssl=require"),
    ],
)
def test_asyncpg_url(pasted: str, expected: str) -> None:
    assert asyncpg_url(pasted) == expected


def test_settings_normalise_the_url() -> None:
    settings = Settings(database_url="postgresql://u:p@h/db?sslmode=require")
    assert settings.database_url == "postgresql+asyncpg://u:p@h/db?ssl=require"


def test_empty_auth_secret_gets_the_local_fallback() -> None:
    key = Settings(auth_secret_key="  ").auth_secret_key
    assert key is not None
    assert len(key.get_secret_value()) >= 32
