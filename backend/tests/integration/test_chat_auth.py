"""Chat is per subject and per student (the RAG pipeline is faked: this tests access)."""

import uuid
from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import AsyncClient

from app.services.rag import pipeline
from tests.integration.helpers import create_subject, login_new_user

pytestmark = pytest.mark.integration

calls: list[dict[str, Any]] = []


async def fake_answer(*_args: Any, **kwargs: Any) -> pipeline.RagResult:
    calls.append(kwargs)

    async def tokens() -> AsyncIterator[str]:
        yield "Hello"

    return pipeline.RagResult(sources=[], tokens=tokens())


@pytest.fixture(autouse=True)
def fake_pipeline(monkeypatch: pytest.MonkeyPatch) -> None:
    calls.clear()
    monkeypatch.setattr(pipeline, "answer", fake_answer)


async def test_logged_in_user_can_chat_about_own_subject(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    url = f"/api/v1/subjects/{subject_id}/chat/stream"
    response = await api.post(url, json={"question": "Hi?"})

    assert response.status_code == 200
    assert "event: token" in response.text
    assert "event: done" in response.text
    assert calls[0]["subject_id"] == uuid.UUID(subject_id)  # the pipeline is told which subject


async def test_chat_about_another_students_subject_is_404(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)
    await login_new_user(api)  # someone else

    url = f"/api/v1/subjects/{subject_id}/chat/stream"
    response = await api.post(url, json={"question": "Hi?"})

    assert response.status_code == 404
    assert calls == []  # never reached retrieval


async def test_failure_during_streaming_ends_with_an_error_event(
    api: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def broken_answer(*_args: Any, **_kwargs: Any) -> pipeline.RagResult:
        async def tokens() -> AsyncIterator[str]:
            raise TypeError("Could not resolve authentication method")
            yield ""  # pragma: no cover  (makes this an async generator)

        return pipeline.RagResult(sources=[], tokens=tokens())

    monkeypatch.setattr(pipeline, "answer", broken_answer)
    await login_new_user(api)
    subject_id = await create_subject(api)

    response = await api.post(
        f"/api/v1/subjects/{subject_id}/chat/stream", json={"question": "Hi?"}
    )

    assert "event: error" in response.text
    assert "The assistant is unavailable right now." in response.text
