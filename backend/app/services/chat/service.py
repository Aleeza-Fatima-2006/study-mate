"""Load, save and clear a subject's chat. Ownership is checked through the subject.

Messages that need the user (`load_chat`, `clear_chat`) check it themselves.
`recent_turns` and `add_message` take a subject id the caller has already checked.
"""

import uuid
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models import ChatMessage, User
from app.models.chat import ChatRole
from app.services.rag.pipeline import Turn
from app.services.subjects.service import get_subject

log = get_logger(__name__)


async def load_chat(session: AsyncSession, user: User, subject_id: uuid.UUID) -> list[ChatMessage]:
    """The whole chat, oldest first. Raises SubjectNotFoundError if it isn't the user's."""
    subject = await get_subject(session, user, subject_id)
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.subject_id == subject.id)
        .order_by(ChatMessage.created_at, ChatMessage.id)
    )
    return list((await session.scalars(stmt)).all())


async def recent_turns(session: AsyncSession, subject_id: uuid.UUID, limit: int) -> list[Turn]:
    """The last `limit` messages, oldest first, for Claude's memory. 0 = no memory."""
    if limit <= 0:
        return []
    stmt = (
        select(ChatMessage.role, ChatMessage.content)
        .where(ChatMessage.subject_id == subject_id)
        .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
        .limit(limit)
    )
    rows = (await session.execute(stmt)).all()
    return [Turn("user" if r.role == "user" else "assistant", r.content) for r in reversed(rows)]


async def add_message(
    session: AsyncSession,
    subject_id: uuid.UUID,
    *,
    role: ChatRole,
    content: str,
    sources: list[dict[str, Any]] | None = None,
) -> ChatMessage:
    message = ChatMessage(subject_id=subject_id, role=role, content=content, sources=sources or [])
    session.add(message)
    await session.commit()
    return message


async def clear_chat(session: AsyncSession, user: User, subject_id: uuid.UUID) -> int:
    """Delete every message of the subject's chat (its notes stay). Returns how many."""
    subject = await get_subject(session, user, subject_id)
    result = await session.execute(delete(ChatMessage).where(ChatMessage.subject_id == subject.id))
    await session.commit()
    deleted = int(getattr(result, "rowcount", 0) or 0)
    log.info("chat.cleared", user_id=str(user.id), subject_id=str(subject.id), messages=deleted)
    return deleted
