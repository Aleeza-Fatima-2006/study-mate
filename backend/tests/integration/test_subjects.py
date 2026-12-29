"""/api/v1/subjects against the real database, including privacy between two students."""

from typing import Any

import pytest
from httpx import AsyncClient

from tests.integration.conftest import new_email

pytestmark = pytest.mark.integration

BASE = "/api/v1/subjects"


async def login_new_user(api: AsyncClient, *, semester: int | None = 3) -> None:
    creds = {"email": new_email(), "password": "correct horse"}
    await api.post("/api/v1/auth/register", json={**creds, "full_name": "Student"})
    assert (await api.post("/api/v1/auth/login", json=creds)).status_code == 200
    if semester is not None:
        await api.patch("/api/v1/profile", json={"semester": semester})


async def create(api: AsyncClient, name: str, kind: str) -> dict[str, Any]:
    response = await api.post(BASE, json={"name": name, "kind": kind})
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


async def test_create_and_list_both_kinds(api: AsyncClient) -> None:
    await login_new_user(api, semester=3)
    db = await create(api, "  Databases ", "semester")
    guitar = await create(api, "Guitar", "self_study")

    assert (db["name"], db["semester"], db["group"]) == ("Databases", 3, "current")
    assert (guitar["semester"], guitar["group"]) == (None, "self_study")
    listed = (await api.get(BASE)).json()
    assert [s["name"] for s in listed] == ["Guitar", "Databases"]  # self-study first


async def test_changing_semester_moves_subjects_to_previous(api: AsyncClient) -> None:
    await login_new_user(api, semester=3)
    await create(api, "Databases", "semester")
    await create(api, "Guitar", "self_study")

    await api.patch("/api/v1/profile", json={"semester": 4})
    await create(api, "Compilers", "semester")

    groups = {s["name"]: (s["group"], s["semester"]) for s in (await api.get(BASE)).json()}
    assert groups == {
        "Guitar": ("self_study", None),
        "Compilers": ("current", 4),
        "Databases": ("previous", 3),
    }


async def test_duplicate_name_in_same_group_is_409_ignoring_case(api: AsyncClient) -> None:
    await login_new_user(api)
    await create(api, "Databases", "semester")

    again = await api.post(BASE, json={"name": "DATABASES", "kind": "semester"})

    assert again.status_code == 409
    # The same name as a self-study subject is a different group, so it's allowed.
    await create(api, "Databases", "self_study")


async def test_semester_subject_without_profile_semester_is_409(api: AsyncClient) -> None:
    await login_new_user(api, semester=None)
    response = await api.post(BASE, json={"name": "Databases", "kind": "semester"})
    assert response.status_code == 409
    assert response.json() == {"detail": "Set your current semester on your profile first"}


async def test_rename_and_delete(api: AsyncClient) -> None:
    await login_new_user(api)
    subject = await create(api, "Databse", "semester")
    url = f"{BASE}/{subject['id']}"

    renamed = await api.patch(url, json={"name": "Databases"})
    assert renamed.json()["name"] == "Databases"

    assert (await api.delete(url)).status_code == 204
    assert (await api.get(url)).status_code == 404
    assert (await api.get(BASE)).json() == []


@pytest.mark.parametrize("bad", [{"name": "", "kind": "semester"}, {"name": "X", "kind": "hobby"}])
async def test_invalid_input_is_422(api: AsyncClient, bad: dict[str, str]) -> None:
    await login_new_user(api)
    assert (await api.post(BASE, json=bad)).status_code == 422


async def test_other_students_subjects_are_invisible(api: AsyncClient) -> None:
    await login_new_user(api)  # student A
    secret = await create(api, "A's subject", "semester")
    url = f"{BASE}/{secret['id']}"

    await login_new_user(api)  # student B (the cookie is replaced)

    assert (await api.get(BASE)).json() == []
    assert (await api.get(url)).status_code == 404
    assert (await api.patch(url, json={"name": "hacked"})).status_code == 404
    assert (await api.delete(url)).status_code == 404


async def test_subjects_require_login(api: AsyncClient) -> None:
    assert (await api.get(BASE)).status_code == 401
    assert (await api.post(BASE, json={"name": "X", "kind": "semester"})).status_code == 401
