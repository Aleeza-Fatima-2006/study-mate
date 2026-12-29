"""Ingestion: raw text -> Document + embedded Chunks in Postgres."""

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.logging import get_logger
from app.models import Chunk, Document
from app.services.rag.chunking import chunk_text
from app.services.rag.embeddings import Embedder

log = get_logger(__name__)


async def ingest_text(
    session: AsyncSession,
    embedder: Embedder,
    *,
    user_id: uuid.UUID,
    subject_id: uuid.UUID,
    title: str,
    text: str,
    source: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> Document:
    settings = get_settings()
    pieces = chunk_text(
        text, chunk_size=settings.rag_chunk_size, overlap=settings.rag_chunk_overlap
    )
    vectors = await embedder.embed([p.content for p in pieces], input_type="document")

    document = Document(
        user_id=user_id,
        subject_id=subject_id,
        title=title,
        source=source,
        metadata_=metadata or {},
    )
    document.chunks = [
        Chunk(chunk_index=p.index, content=p.content, embedding=v)
        for p, v in zip(pieces, vectors, strict=True)
    ]
    session.add(document)
    await session.commit()
    await session.refresh(document)
    log.info(
        "rag.ingested",
        document_id=str(document.id),
        subject_id=str(subject_id),
        chunks=len(pieces),
    )
    return document
