"""GET/PATCH /api/v1/profile against the real database."""

import pytest
from httpx import AsyncClient

from tests.integration.conftest import new_email

pytestmark = pytest.mark.integration


async def login_new_user(api: AsyncClient) -> str:
    email = new_email()
    creds = {"email": email, "password": "correct horse"}
    await api.post("/api/v1/auth/register", json={**creds, "full_name": "Ali Khan"})
    assert (await api.post("/api/v1/auth/login", json=creds)).status_code == 200
    return email.lower()


async def test_new_profile_is_empty(api: AsyncClient) -> None:
    email = await login_new_user(api)
    response = await api.get("/api/v1/profile")
    assert response.status_code == 200
    assert response.json() == {
        "email": email,
        "full_name": "Ali Khan",
        "university": None,
        "degree": None,
        "semester": None,
        "interests": [],
    }


async def test_patch_changes_only_sent_fields_and_persists(api: AsyncClient) -> None:
    await login_new_user(api)
    first = {"university": "UoL", "degree": "BS CS", "semester": 3, "interests": ["AI", "ai"]}
    assert (await api.patch("/api/v1/profile", json=first)).status_code == 200

    response = await api.patch("/api/v1/profile", json={"semester": 4})

    assert response.status_code == 200
    body = (await api.get("/api/v1/profile")).json()  # read back from the database
    assert body["semester"] == 4
    assert body["university"] == "UoL"
    assert body["interests"] == ["AI"]


async def test_patch_rejects_out_of_range_semester(api: AsyncClient) -> None:
    await login_new_user(api)
    assert (await api.patch("/api/v1/profile", json={"semester": 13})).status_code == 422


async def test_email_cannot_be_changed_through_profile(api: AsyncClient) -> None:
    email = await login_new_user(api)
    await api.patch("/api/v1/profile", json={"email": "other@auth-test.example"})
    assert (await api.get("/api/v1/profile")).json()["email"] == email


async def test_profile_requires_login(api: AsyncClient) -> None:
    assert (await api.get("/api/v1/profile")).status_code == 401
    assert (await api.patch("/api/v1/profile", json={"semester": 2})).status_code == 401
