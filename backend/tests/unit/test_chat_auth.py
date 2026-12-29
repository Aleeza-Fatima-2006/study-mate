"""Chat requires login. Rejected before any DB query, so no database is needed."""

import uuid

from fastapi.testclient import TestClient

from app.core.config import get_settings

URL = f"/api/v1/subjects/{uuid.uuid4()}/chat/stream"


def test_chat_without_login_is_401(client: TestClient) -> None:
    response = client.post(URL, json={"question": "What is RAG?"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Not logged in"}


def test_chat_with_invalid_cookie_is_401(client: TestClient) -> None:
    client.cookies.set(get_settings().auth_cookie_name, "garbage")
    assert client.post(URL, json={"question": "What is RAG?"}).status_code == 401


def test_old_global_chat_endpoint_is_gone(client: TestClient) -> None:
    assert client.post("/api/v1/chat/stream", json={"question": "x"}).status_code == 404
