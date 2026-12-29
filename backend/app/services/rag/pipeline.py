"""End-to-end RAG answer: embed query -> retrieve -> prompt -> stream from Claude."""

import uuid
from collections.abc import AsyncIterator
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.services.llm.client import stream_text
from app.services.llm.prompts import RAG_SYSTEM_V1, build_rag_user_message
from app.services.rag.embeddings import Embedder
from app.services.rag.retriever import RetrievedChunk, search_chunks


@dataclass(frozen=True, slots=True)
class RagResult:
    sources: list[RetrievedChunk]
    tokens: AsyncIterator[str]


async def answer(
    session: AsyncSession,
    embedder: Embedder,
    question: str,
    *,
    user_id: uuid.UUID,
    subject_id: uuid.UUID,
) -> RagResult:
    """Answer from one subject's notes only. The caller must have checked the subject is
    the user's (services/subjects/service.get_subject)."""
    settings = get_settings()
    [query_vec] = await embedder.embed([question], input_type="query")
    sources = await search_chunks(
        session, query_vec, top_k=settings.rag_top_k, user_id=user_id, subject_id=subject_id
    )

    user_message = build_rag_user_message(
        question, [(i + 1, s.content) for i, s in enumerate(sources)]
    )
    tokens = stream_text(
        system=RAG_SYSTEM_V1,
        messages=[{"role": "user", "content": user_message}],
    )
    return RagResult(sources=sources, tokens=tokens)
