"""/api/v1/semester/review against the real database."""

from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import AsyncClient

from app.services.rag import pipeline
from tests.integration.helpers import add_note, create_subject, login_new_user

pytestmark = pytest.mark.integration

URL = "/api/v1/semester/review"


@pytest.fixture(autouse=True)
def fake_pipeline(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_answer(*_args: Any, **_kwargs: Any) -> pipeline.RagResult:
        async def tokens() -> AsyncIterator[str]:
            yield "answer"

        return pipeline.RagResult(sources=[], tokens=tokens())

    monkeypatch.setattr(pipeline, "answer", fake_answer)


async def review(api: AsyncClient) -> dict[str, Any]:
    response = await api.get(URL)
    assert response.status_code == 200
    body: dict[str, Any] = response.json()
    return body


async def submit(api: AsyncClient, **body: Any) -> Any:
    return await api.post(URL, json=body)


async def setup_semester_3(api: AsyncClient) -> dict[str, str]:
    """Semester 3 with Databases (a note + chat) and Networks, plus self-study Guitar.
    Then the student moves to semester 4."""
    await login_new_user(api, semester=3)
    ids = {
        "Databases": await create_subject(api, "Databases"),
        "Networks": await create_subject(api, "Networks"),
        "Guitar": await create_subject(api, "Guitar", "self_study"),
    }
    await add_note(api, ids["Databases"], "Lecture 1", "Normalization.")
    await api.post(f"/api/v1/subjects/{ids['Databases']}/chat/stream", json={"question": "Hi"})
    await api.patch("/api/v1/profile", json={"semester": 4})
    return ids


async def test_new_student_with_a_semester_is_asked_for_subjects(api: AsyncClient) -> None:
    await login_new_user(api, semester=1)
    assert await review(api) == {"semester": 1, "needs_review": [], "has_current_subjects": False}


async def test_after_changing_semester_old_subjects_need_review_but_not_self_study(
    api: AsyncClient,
) -> None:
    await setup_semester_3(api)

    body = await review(api)

    assert body["semester"] == 4
    assert sorted(s["name"] for s in body["needs_review"]) == ["Databases", "Networks"]
    assert body["has_current_subjects"] is False


async def test_the_three_choices_and_new_subjects(api: AsyncClient) -> None:
    ids = await setup_semester_3(api)

    response = await submit(
        api,
        decisions=[
            {"subject_id": ids["Databases"], "action": "delete_chat"},
            {"subject_id": ids["Networks"], "action": "delete_subject"},
        ],
        new_subjects=["Compilers", "Operating Systems"],
    )

    assert response.status_code == 200
    assert response.json() == {"semester": 4, "needs_review": [], "has_current_subjects": True}

    subjects = {s["name"]: s for s in (await api.get("/api/v1/subjects")).json()}
    assert set(subjects) == {"Databases", "Guitar", "Compilers", "Operating Systems"}
    db = subjects["Databases"]
    assert (db["group"], db["archived"]) == ("previous", True)
    # delete_chat: chat gone, notes kept
    assert (await api.get(f"/api/v1/subjects/{db['id']}/chat")).json() == []
    notes = (await api.get(f"/api/v1/subjects/{db['id']}/documents")).json()
    assert [n["title"] for n in notes] == ["Lecture 1"]
    assert (subjects["Compilers"]["group"], subjects["Compilers"]["semester"]) == ("current", 4)


async def test_keep_keeps_chat_and_notes(api: AsyncClient) -> None:
    ids = await setup_semester_3(api)

    await submit(api, decisions=[{"subject_id": ids["Databases"], "action": "keep"}])

    chat = (await api.get(f"/api/v1/subjects/{ids['Databases']}/chat")).json()
    assert len(chat) == 2
    remaining = [s["name"] for s in (await review(api))["needs_review"]]
    assert remaining == ["Networks"]  # not decided yet, so it's still asked about


async def test_self_study_subject_is_refused_and_nothing_changes(api: AsyncClient) -> None:
    ids = await setup_semester_3(api)

    response = await submit(
        api,
        decisions=[
            {"subject_id": ids["Databases"], "action": "delete_subject"},
            {"subject_id": ids["Guitar"], "action": "delete_subject"},
        ],
    )

    assert response.status_code == 422
    assert "self-study" in response.json()["detail"]
    names = {s["name"] for s in (await api.get("/api/v1/subjects")).json()}
    assert names == {"Databases", "Networks", "Guitar"}  # all or nothing: Databases survived


async def test_duplicate_new_subject_rolls_everything_back(api: AsyncClient) -> None:
    ids = await setup_semester_3(api)
    await create_subject(api, "Compilers")  # already exists in semester 4

    response = await submit(
        api,
        decisions=[{"subject_id": ids["Networks"], "action": "delete_subject"}],
        new_subjects=["compilers"],
    )

    assert response.status_code == 409
    names = {s["name"] for s in (await api.get("/api/v1/subjects")).json()}
    assert "Networks" in names


async def test_another_students_subject_is_404(api: AsyncClient) -> None:
    ids = await setup_semester_3(api)
    await login_new_user(api, semester=4)  # student B

    response = await submit(api, decisions=[{"subject_id": ids["Databases"], "action": "keep"}])

    assert response.status_code == 404


async def test_review_without_semester_is_409(api: AsyncClient) -> None:
    await login_new_user(api, semester=None)
    assert (await submit(api, new_subjects=["X"])).status_code == 409


async def test_review_requires_login(api: AsyncClient) -> None:
    assert (await api.get(URL)).status_code == 401
    assert (await submit(api)).status_code == 401
