"""Shared fixtures for tests against the real database (needs `make db-up` + `make migrate`)."""

import uuid
from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.db.session import get_session, get_session_factory
from app.main import create_app
from app.models import User

# Every test email uses this domain, so cleanup can never touch real accounts.
TEST_DOMAIN = "auth-test.example"


def new_email() -> str:
    return f"Student-{uuid.uuid4().hex[:8]}@{TEST_DOMAIN}"


@pytest.fixture
async def sessions() -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    # NullPool: no connections are reused across the per-test event loops.
    engine = create_async_engine(get_settings().database_url, poolclass=NullPool)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    yield factory
    async with factory() as s:
        await s.execute(delete(User).where(User.email.like(f"%@{TEST_DOMAIN}")))
        await s.commit()
    await engine.dispose()


@pytest.fixture
async def api(sessions: async_sessionmaker[AsyncSession]) -> AsyncIterator[AsyncClient]:
    """HTTP client for the app. Keeps cookies between requests, like a browser."""
    app = create_app()

    async def override() -> AsyncIterator[AsyncSession]:
        async with sessions() as s:
            yield s

    app.dependency_overrides[get_session] = override
    app.dependency_overrides[get_session_factory] = lambda: sessions
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
