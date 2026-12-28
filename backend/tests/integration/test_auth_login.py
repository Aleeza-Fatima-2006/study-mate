"""Login -> /me -> logout against the real database, with cookies kept like a browser."""

import pytest
from httpx import AsyncClient

from app.core.config import get_settings
from tests.integration.conftest import new_email

pytestmark = pytest.mark.integration

PASSWORD = "correct horse"


async def register(api: AsyncClient) -> str:
    email = new_email()
    body = {"email": email, "password": PASSWORD, "full_name": "Ali Khan"}
    assert (await api.post("/api/v1/auth/register", json=body)).status_code == 201
    return email


async def test_login_sets_httponly_cookie_and_me_works(api: AsyncClient) -> None:
    email = await register(api)

    response = await api.post(
        "/api/v1/auth/login", json={"email": email.upper(), "password": PASSWORD}
    )

    assert response.status_code == 200
    assert response.json()["email"] == email.lower()
    set_cookie = response.headers["set-cookie"].lower()
    assert set_cookie.startswith(get_settings().auth_cookie_name + "=")
    assert "httponly" in set_cookie
    assert "samesite=lax" in set_cookie

    me = await api.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == email.lower()


@pytest.mark.parametrize("who", ["wrong-password", "unknown-email"])
async def test_bad_login_is_401_with_same_message(api: AsyncClient, who: str) -> None:
    email = await register(api) if who == "wrong-password" else new_email()
    password = "wrong password" if who == "wrong-password" else PASSWORD

    response = await api.post("/api/v1/auth/login", json={"email": email, "password": password})

    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect email or password"}
    assert "set-cookie" not in response.headers


async def test_me_without_cookie_is_401(api: AsyncClient) -> None:
    response = await api.get("/api/v1/auth/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not logged in"}


async def test_me_with_garbage_cookie_is_401(api: AsyncClient) -> None:
    api.cookies.set(get_settings().auth_cookie_name, "garbage")
    assert (await api.get("/api/v1/auth/me")).status_code == 401


async def test_logout_clears_cookie(api: AsyncClient) -> None:
    email = await register(api)
    await api.post("/api/v1/auth/login", json={"email": email, "password": PASSWORD})
    assert (await api.get("/api/v1/auth/me")).status_code == 200

    response = await api.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert (await api.get("/api/v1/auth/me")).status_code == 401
