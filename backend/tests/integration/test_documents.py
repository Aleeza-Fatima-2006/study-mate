"""Notes inside subjects, and retrieval that never crosses subjects or students."""

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import get_settings
from app.models import Subject, User
from app.services.rag.embeddings import FakeEmbedder
from app.services.rag.ingest import ingest_text
from app.services.rag.retriever import search_chunks
from tests.integration.conftest import new_email
from tests.integration.helpers import add_note, create_subject, login_new_user

pytestmark = pytest.mark.integration


async def test_add_list_and_delete_notes(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    note = await add_note(api, subject_id, "Normal forms", "1NF, 2NF and 3NF remove redundancy.")
    assert note["subject_id"] == subject_id

    listed = (await api.get(f"/api/v1/subjects/{subject_id}/documents")).json()
    assert [d["title"] for d in listed] == ["Normal forms"]

    assert (await api.delete(f"/api/v1/documents/{note['id']}")).status_code == 204
    assert (await api.get(f"/api/v1/subjects/{subject_id}/documents")).json() == []


async def test_notes_of_another_student_are_invisible(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)
    note = await add_note(api, subject_id, "Secret", "A's private notes.")

    await login_new_user(api)  # student B

    base = f"/api/v1/subjects/{subject_id}/documents"
    assert (await api.get(base)).status_code == 404
    assert (await api.post(base, json={"title": "x", "text": "y"})).status_code == 404
    assert (await api.delete(f"/api/v1/documents/{note['id']}")).status_code == 404


async def test_deleting_a_subject_deletes_its_notes(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)
    note = await add_note(api, subject_id, "Gone soon", "text")

    await api.delete(f"/api/v1/subjects/{subject_id}")

    assert (await api.delete(f"/api/v1/documents/{note['id']}")).status_code == 404


async def test_notes_require_login(api: AsyncClient) -> None:
    url = f"/api/v1/subjects/{uuid.uuid4()}/documents"
    assert (await api.get(url)).status_code == 401
    assert (await api.post(url, json={"title": "x", "text": "y"})).status_code == 401


async def test_retrieval_only_searches_one_subject_of_one_student(
    sessions: async_sessionmaker[AsyncSession],
) -> None:
    """The privacy guarantee at the lowest level: search_chunks never crosses the filter."""
    embedder = FakeEmbedder(get_settings().embedding_dim)
    async with sessions() as s:
        a = User(email=new_email().lower(), hashed_password="x", full_name="A", semester=3)
        b = User(email=new_email().lower(), hashed_password="x", full_name="B", semester=3)
        s.add_all([a, b])
        await s.flush()
        a_db = Subject(user_id=a.id, name="DB", kind="semester", semester=3)
        a_ai = Subject(user_id=a.id, name="AI", kind="self_study")
        b_db = Subject(user_id=b.id, name="DB", kind="semester", semester=3)
        s.add_all([a_db, a_ai, b_db])
        await s.commit()

        same_text = "Normalization splits tables to remove redundancy."
        for owner, subj, title in [(a, a_db, "A DB"), (a, a_ai, "A AI"), (b, b_db, "B DB")]:
            await ingest_text(
                s, embedder, user_id=owner.id, subject_id=subj.id, title=title, text=same_text
            )

        [query] = await embedder.embed([same_text], input_type="query")

        hits = await search_chunks(s, query, top_k=10, user_id=a.id, subject_id=a_db.id)
        assert {h.document_title for h in hits} == {"A DB"}

        # Right subject id, wrong owner: nothing (the second guard).
        assert await search_chunks(s, query, top_k=10, user_id=b.id, subject_id=a_db.id) == []
