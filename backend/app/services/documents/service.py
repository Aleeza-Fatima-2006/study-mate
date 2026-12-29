"""Add, list and delete a student's notes. Every function checks ownership first.

Another student's subject or document behaves exactly like a missing one
(SubjectNotFoundError / DocumentNotFoundError), so its existence is never confirmed.
"""

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models import Document, User
from app.services.rag.embeddings import Embedder
from app.services.rag.ingest import ingest_text
from app.services.subjects.service import get_subject

log = get_logger(__name__)


class DocumentNotFoundError(Exception):
    """No such document for this user."""


async def add_text_document(
    session: AsyncSession,
    embedder: Embedder,
    user: User,
    subject_id: uuid.UUID,
    *,
    title: str,
    text: str,
    source: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> Document:
    """Chunk, embed and store text as a note of the user's subject.

    Raises SubjectNotFoundError if the subject isn't the user's.
    """
    subject = await get_subject(session, user, subject_id)
    return await ingest_text(
        session,
        embedder,
        user_id=user.id,
        subject_id=subject.id,
        title=title,
        text=text,
        source=source,
        metadata=metadata,
    )


async def list_documents(
    session: AsyncSession, user: User, subject_id: uuid.UUID
) -> list[Document]:
    """The subject's notes, newest first. Raises SubjectNotFoundError if it isn't the user's."""
    subject = await get_subject(session, user, subject_id)
    stmt = (
        select(Document)
        .where(Document.subject_id == subject.id, Document.user_id == user.id)
        .order_by(Document.created_at.desc())
    )
    return list((await session.scalars(stmt)).all())


async def delete_document(session: AsyncSession, user: User, document_id: uuid.UUID) -> None:
    """Delete a note and its chunks. Raises DocumentNotFoundError if it isn't the user's."""
    document = await session.scalar(
        select(Document).where(Document.id == document_id, Document.user_id == user.id)
    )
    if document is None:
        raise DocumentNotFoundError
    await session.delete(document)
    await session.commit()
    log.info("documents.deleted", user_id=str(user.id), document_id=str(document_id))
