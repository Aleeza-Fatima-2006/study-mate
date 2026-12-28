"""A logged-in user can use chat (the RAG pipeline is faked: this tests access, not answers)."""

from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import AsyncClient

from app.services.rag import pipeline
from tests.integration.conftest import new_email

pytestmark = pytest.mark.integration


async def fake_answer(*_args: Any) -> pipeline.RagResult:
    async def tokens() -> AsyncIterator[str]:
        yield "Hello"

    return pipeline.RagResult(sources=[], tokens=tokens())


async def test_logged_in_user_can_chat(api: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pipeline, "answer", fake_answer)
    email = new_email()
    creds = {"email": email, "password": "correct horse"}
    await api.post("/api/v1/auth/register", json={**creds, "full_name": "Ali"})
    await api.post("/api/v1/auth/login", json=creds)

    response = await api.post("/api/v1/chat/stream", json={"question": "Hi?"})

    assert response.status_code == 200
    assert "event: token" in response.text
    assert "event: done" in response.text
