"""End-to-end RAG answer: embed query -> retrieve -> prompt (+ chat history) -> stream."""

import uuid
from collections.abc import AsyncIterator, Sequence
from dataclasses import dataclass
from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.services.llm.client import Message, stream_text
from app.services.llm.prompts import RAG_SYSTEM_V2, build_rag_user_message
from app.services.rag.embeddings import Embedder
from app.services.rag.retriever import RetrievedChunk, search_chunks

Role = Literal["user", "assistant"]


@dataclass(frozen=True, slots=True)
class Turn:
    """One earlier chat message, as sent back to Claude for context."""

    role: Role
    content: str


@dataclass(frozen=True, slots=True)
class RagResult:
    sources: list[RetrievedChunk]
    tokens: AsyncIterator[str]


def _message(role: Role, content: str) -> Message:
    if role == "user":
        return {"role": "user", "content": content}
    return {"role": "assistant", "content": content}


def build_messages(history: Sequence[Turn], current_user_message: str) -> list[Message]:
    """Earlier turns (oldest first) + the new user message, shaped for the Messages API.

    The API wants the conversation to start with the user and to alternate roles, but saved
    chats don't always look like that: an answer may have failed (two user messages in a row)
    or the history window may start on an answer. So we drop leading answers and join
    same-role neighbours. Only the new message carries retrieved <context>; earlier questions
    are kept as the student typed them.
    """
    turns: list[Turn] = [t for t in history if t.content.strip()]
    while turns and turns[0].role == "assistant":
        turns.pop(0)
    turns.append(Turn("user", current_user_message))

    merged: list[Turn] = []
    for turn in turns:
        if merged and merged[-1].role == turn.role:
            merged[-1] = Turn(turn.role, f"{merged[-1].content}\n\n{turn.content}")
        else:
            merged.append(turn)
    return [_message(t.role, t.content) for t in merged]


async def answer(
    session: AsyncSession,
    embedder: Embedder,
    question: str,
    *,
    user_id: uuid.UUID,
    subject_id: uuid.UUID,
    history: Sequence[Turn] = (),
) -> RagResult:
    """Answer from one subject's notes only, remembering `history` (recent chat messages).

    The caller must have checked the subject is the user's (services/subjects/service).
    Retrieval uses only the new question, so the sources always fit what was just asked.
    """
    settings = get_settings()
    [query_vec] = await embedder.embed([question], input_type="query")
    sources = await search_chunks(
        session, query_vec, top_k=settings.rag_top_k, user_id=user_id, subject_id=subject_id
    )

    user_message = build_rag_user_message(
        question, [(i + 1, s.content) for i, s in enumerate(sources)]
    )
    tokens = stream_text(system=RAG_SYSTEM_V2, messages=build_messages(history, user_message))
    return RagResult(sources=sources, tokens=tokens)
