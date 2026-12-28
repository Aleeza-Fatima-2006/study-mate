"""POST /api/v1/auth/register against the real database (needs `make db-up` + `make migrate`)."""

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models import User
from app.services.auth.passwords import verify_password
from tests.integration.conftest import new_email

pytestmark = pytest.mark.integration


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
