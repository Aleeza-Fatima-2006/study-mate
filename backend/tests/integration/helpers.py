"""Small helpers shared by integration tests."""

from typing import Any

from httpx import AsyncClient

from tests.integration.conftest import new_email


async def login_new_user(api: AsyncClient, *, semester: int | None = 3) -> None:
    """Register + log in a fresh student (replacing any previous login cookie)."""
    creds = {"email": new_email(), "password": "correct horse"}
    await api.post("/api/v1/auth/register", json={**creds, "full_name": "Student"})
    assert (await api.post("/api/v1/auth/login", json=creds)).status_code == 200
    if semester is not None:
        await api.patch("/api/v1/profile", json={"semester": semester})


async def create_subject(api: AsyncClient, name: str = "Databases", kind: str = "semester") -> str:
    response = await api.post("/api/v1/subjects", json={"name": name, "kind": kind})
    assert response.status_code == 201, response.text
    subject_id: str = response.json()["id"]
    return subject_id


async def add_note(api: AsyncClient, subject_id: str, title: str, text: str) -> dict[str, Any]:
    response = await api.post(
        f"/api/v1/subjects/{subject_id}/documents", json={"title": title, "text": text}
    )
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body
