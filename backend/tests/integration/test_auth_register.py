"""POST /api/v1/auth/register against the real database (needs `make db-up` + `make migrate`)."""

import uuid
from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings
from app.db.session import get_session
from app.main import create_app
from app.models import User
from app.services.auth.passwords import verify_password

pytestmark = pytest.mark.integration

# Every test email uses this domain, so cleanup can never touch real accounts.
TEST_DOMAIN = "register-test.example"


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
    app = create_app()

    async def override() -> AsyncIterator[AsyncSession]:
        async with sessions() as s:
            yield s

    app.dependency_overrides[get_session] = override
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


def new_email() -> str:
    return f"Student-{uuid.uuid4().hex[:8]}@{TEST_DOMAIN}"


async def test_register_creates_user_with_hashed_password(
    api: AsyncClient, sessions: async_sessionmaker[AsyncSession]
) -> None:
    email = new_email()
    body = {"email": email, "password": "correct horse", "full_name": "  Ali Khan "}

    response = await api.post("/api/v1/auth/register", json=body)

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == email.lower()
    assert data["full_name"] == "Ali Khan"
    assert set(data) == {"id", "email", "full_name", "created_at"}  # no password hash leaked

    async with sessions() as s:
        user = (await s.scalars(select(User).where(User.email == email.lower()))).one()
    assert user.hashed_password != "correct horse"
    assert verify_password(user.hashed_password, "correct horse")


async def test_register_duplicate_email_any_case_is_409(api: AsyncClient) -> None:
    email = new_email()
    body = {"email": email, "password": "correct horse", "full_name": "Ali"}
    assert (await api.post("/api/v1/auth/register", json=body)).status_code == 201

    again = await api.post("/api/v1/auth/register", json={**body, "email": email.upper()})

    assert again.status_code == 409
    assert again.json() == {"detail": "Email is already registered"}


@pytest.mark.parametrize(
    "override",
    [
        {"email": "not-an-email"},
        {"password": "short"},
        {"full_name": "   "},
    ],
)
async def test_register_rejects_invalid_input(api: AsyncClient, override: dict[str, str]) -> None:
    body = {"email": new_email(), "password": "correct horse", "full_name": "Ali", **override}
    assert (await api.post("/api/v1/auth/register", json=body)).status_code == 422
