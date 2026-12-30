"""Chat service ownership checks and the memory limit (fake session, no DB)."""

import uuid
from typing import Any, cast

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.services.chat.service import clear_chat, load_chat, recent_turns
from app.services.subjects.service import SubjectNotFoundError


class EmptySession:
    """Every lookup finds nothing (the subject is someone else's); counts writes."""

    def __init__(self) -> None:
        self.queries = 0

    async def scalar(self, _stmt: Any) -> None:
        return None

    async def execute(self, _stmt: Any) -> None:
        self.queries += 1


def user() -> User:
    return User(id=uuid.uuid4(), email="a@x.com", hashed_password="x", full_name="A")


async def test_load_foreign_chat_is_refused() -> None:
    with pytest.raises(SubjectNotFoundError):
        await load_chat(cast(AsyncSession, EmptySession()), user(), uuid.uuid4())


async def test_clear_foreign_chat_is_refused_without_deleting() -> None:
    session = EmptySession()
    with pytest.raises(SubjectNotFoundError):
        await clear_chat(cast(AsyncSession, session), user(), uuid.uuid4())
    assert session.queries == 0


async def test_zero_memory_skips_the_query() -> None:
    session = EmptySession()
    assert await recent_turns(cast(AsyncSession, session), uuid.uuid4(), 0) == []
    assert session.queries == 0
