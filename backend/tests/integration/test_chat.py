"""A subject's saved chat and its memory (the RAG pipeline is faked: no Claude calls)."""

from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import AsyncClient

from app.core.config import get_settings
from app.services.rag import pipeline
from app.services.rag.retriever import RetrievedChunk
from tests.integration.helpers import add_note, create_subject, login_new_user

pytestmark = pytest.mark.integration

histories: list[list[pipeline.Turn]] = []


def fake_answer_saying(reply: str, *, fail: bool = False) -> Any:
    async def fake_answer(*_args: Any, **kwargs: Any) -> pipeline.RagResult:
        histories.append(list(kwargs["history"]))

        async def tokens() -> AsyncIterator[str]:
            if fail:
                raise TypeError("Could not resolve authentication method")
            for word in reply.split(" "):
                yield word + " "

        source = RetrievedChunk(
            chunk_id=kwargs["subject_id"],  # any uuid will do for a fake source
            document_id=kwargs["subject_id"],
            document_title="Lecture 1",
            content="Normalization removes redundancy.",
            score=0.9,
        )
        return pipeline.RagResult(sources=[source], tokens=tokens())

    return fake_answer


@pytest.fixture(autouse=True)
def fake_pipeline(monkeypatch: pytest.MonkeyPatch) -> None:
    histories.clear()
    monkeypatch.setattr(pipeline, "answer", fake_answer_saying("It removes redundancy."))


async def ask(api: AsyncClient, subject_id: str, question: str) -> str:
    response = await api.post(
        f"/api/v1/subjects/{subject_id}/chat/stream", json={"question": question}
    )
    assert response.status_code == 200
    return response.text


async def chat_of(api: AsyncClient, subject_id: str) -> list[dict[str, Any]]:
    response = await api.get(f"/api/v1/subjects/{subject_id}/chat")
    assert response.status_code == 200
    messages: list[dict[str, Any]] = response.json()
    return messages


async def test_question_and_answer_are_saved_with_sources(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    await ask(api, subject_id, "What is normalization for?")

    messages = await chat_of(api, subject_id)
    assert [(m["role"], m["content"].strip()) for m in messages] == [
        ("user", "What is normalization for?"),
        ("assistant", "It removes redundancy."),
    ]
    assert messages[0]["sources"] == []
    assert messages[1]["sources"][0]["document_title"] == "Lecture 1"


async def test_follow_up_questions_get_the_earlier_messages(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    await ask(api, subject_id, "What is normalization for?")
    await ask(api, subject_id, "Explain that more simply")

    assert histories[0] == []  # the first question has no memory
    assert [(t.role, t.content.strip()) for t in histories[1]] == [
        ("user", "What is normalization for?"),
        ("assistant", "It removes redundancy."),
    ]


async def test_memory_is_limited_to_the_most_recent_messages(
    api: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(get_settings(), "chat_history_messages", 2)
    await login_new_user(api)
    subject_id = await create_subject(api)

    for question in ["Q1", "Q2", "Q3"]:
        await ask(api, subject_id, question)

    # Before Q3 the chat held Q1, A1, Q2, A2; only the last two are remembered.
    assert [t.role for t in histories[2]] == ["user", "assistant"]
    assert histories[2][0].content == "Q2"


async def test_failed_answer_saves_only_the_question(
    api: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(pipeline, "answer", fake_answer_saying("", fail=True))
    await login_new_user(api)
    subject_id = await create_subject(api)

    body = await ask(api, subject_id, "Hello?")

    assert "event: error" in body
    assert [m["role"] for m in await chat_of(api, subject_id)] == ["user"]


async def test_each_subject_has_its_own_chat(api: AsyncClient) -> None:
    await login_new_user(api)
    databases = await create_subject(api, "Databases")
    guitar = await create_subject(api, "Guitar", "self_study")

    await ask(api, databases, "About databases")

    assert len(await chat_of(api, databases)) == 2
    assert await chat_of(api, guitar) == []


async def test_deleting_the_chat_keeps_the_notes(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)
    await add_note(api, subject_id, "Lecture 1", "Normalization removes redundancy.")
    await ask(api, subject_id, "What is normalization for?")

    assert (await api.delete(f"/api/v1/subjects/{subject_id}/chat")).status_code == 204

    assert await chat_of(api, subject_id) == []
    notes = (await api.get(f"/api/v1/subjects/{subject_id}/documents")).json()
    assert [n["title"] for n in notes] == ["Lecture 1"]


async def test_another_students_chat_is_invisible(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)
    await ask(api, subject_id, "A's private question")

    await login_new_user(api)  # student B

    url = f"/api/v1/subjects/{subject_id}/chat"
    assert (await api.get(url)).status_code == 404
    assert (await api.delete(url)).status_code == 404
