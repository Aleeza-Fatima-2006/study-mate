"""Vector retrieval over pgvector (cosine distance, HNSW index), inside one subject only.

Privacy: every search is filtered by subject AND owner, so a student's question can never
retrieve another student's notes, even if a subject id leaked.
"""

import uuid
from dataclasses import dataclass

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chunk, Document


@dataclass(frozen=True, slots=True)
class RetrievedChunk:
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_title: str
    content: str
    score: float  # cosine similarity in [-1, 1]; higher is better


async def search_chunks(
    session: AsyncSession,
    query_embedding: list[float],
    *,
    top_k: int,
    user_id: uuid.UUID,
    subject_id: uuid.UUID,
) -> list[RetrievedChunk]:
    # A plain HNSW scan finds the nearest chunks of ALL students first and filters afterwards,
    # which can leave fewer than top_k (or zero) results for one subject. pgvector 0.8's
    # iterative scan keeps searching until enough rows pass the filter. "relaxed_order" may
    # return rows slightly out of order, so we sort again below. SET LOCAL = this transaction.
    await session.execute(text("SET LOCAL hnsw.iterative_scan = relaxed_order"))

    distance = Chunk.embedding.cosine_distance(query_embedding).label("distance")
    stmt = (
        select(Chunk.id, Chunk.document_id, Document.title, Chunk.content, distance)
        .join(Document, Document.id == Chunk.document_id)
        .where(Document.subject_id == subject_id, Document.user_id == user_id)
        .order_by(distance)
        .limit(top_k)
    )
    rows = sorted((await session.execute(stmt)).all(), key=lambda r: float(r.distance))
    return [
        RetrievedChunk(
            chunk_id=r.id,
            document_id=r.document_id,
            document_title=r.title,
            content=r.content,
            score=1.0 - float(r.distance),
        )
        for r in rows
    ]
