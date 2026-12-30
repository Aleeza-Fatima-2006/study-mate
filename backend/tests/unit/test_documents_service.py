"""Notes service ownership checks (fake session: every lookup finds nothing)."""

import uuid
from typing import Any, cast

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models import User
from app.services.documents.service import (
    DocumentNotFoundError,
    add_text_document,
    add_uploaded_document,
    delete_document,
    list_documents,
)
from app.services.rag.embeddings import FakeEmbedder
from app.services.subjects.service import SubjectNotFoundError


class EmptySession:
    """Behaves as if the subject/document belongs to someone else (lookup returns None)."""

    def __init__(self) -> None:
        self.writes = 0

    async def scalar(self, _stmt: Any) -> None:
        return None

    def add(self, _obj: Any) -> None:
        self.writes += 1

    async def delete(self, _obj: Any) -> None:
        self.writes += 1

    async def commit(self) -> None:
        self.writes += 1


def user() -> User:
    return User(id=uuid.uuid4(), email="a@x.com", hashed_password="x", full_name="A")


async def test_add_note_to_foreign_subject_is_refused_before_embedding() -> None:
    session = EmptySession()
    with pytest.raises(SubjectNotFoundError):
        await add_text_document(
            cast(AsyncSession, session),
            FakeEmbedder(get_settings().embedding_dim),
            user(),
            uuid.uuid4(),
            title="x",
            text="y",
        )
    assert session.writes == 0


async def test_list_notes_of_foreign_subject_is_refused() -> None:
    with pytest.raises(SubjectNotFoundError):
        await list_documents(cast(AsyncSession, EmptySession()), user(), uuid.uuid4())


async def test_delete_foreign_note_is_refused() -> None:
    session = EmptySession()
    with pytest.raises(DocumentNotFoundError):
        await delete_document(cast(AsyncSession, session), user(), uuid.uuid4())
    assert session.writes == 0


async def test_upload_to_foreign_subject_is_refused_before_parsing() -> None:
    session = EmptySession()
    with pytest.raises(SubjectNotFoundError):
        await add_uploaded_document(
            cast(AsyncSession, session),
            FakeEmbedder(get_settings().embedding_dim),
            user(),
            uuid.uuid4(),
            filename="notes.md",
            data=b"# hi",
        )
    assert session.writes == 0
