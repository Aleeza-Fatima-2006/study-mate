"""Vector retrieval over pgvector (cosine distance, HNSW index)."""

import uuid
from dataclasses import dataclass

from sqlalchemy import select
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
    session: AsyncSession, query_embedding: list[float], *, top_k: int
) -> list[RetrievedChunk]:
    distance = Chunk.embedding.cosine_distance(query_embedding).label("distance")
    stmt = (
        select(Chunk.id, Chunk.document_id, Document.title, Chunk.content, distance)
        .join(Document, Document.id == Chunk.document_id)
        .order_by(distance)
        .limit(top_k)
    )
    rows = (await session.execute(stmt)).all()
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
