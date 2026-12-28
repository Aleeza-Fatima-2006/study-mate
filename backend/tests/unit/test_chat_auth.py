"""Chat requires login. Rejected before any DB query, so no database is needed."""

from fastapi.testclient import TestClient

from app.core.config import get_settings


def test_chat_without_login_is_401(client: TestClient) -> None:
    response = client.post("/api/v1/chat/stream", json={"question": "What is RAG?"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Not logged in"}


def test_chat_with_invalid_cookie_is_401(client: TestClient) -> None:
    client.cookies.set(get_settings().auth_cookie_name, "garbage")
    response = client.post("/api/v1/chat/stream", json={"question": "What is RAG?"})
    assert response.status_code == 401
