"""A subject's saved chat. Requires login; another student's subject is always 404.

Event protocol of the stream (documented in docs/api/README.md#chat-stream):
  event: sources  data: [SourceRef, ...]     (once, first)
  event: token    data: {"text": "..."}       (many)
  event: done     data: {}                    (once, last)
  event: error    data: {"message": "..."}    (on failure)
"""

import json
import uuid
from collections.abc import AsyncIterator
from typing import Annotated, Any

import anthropic
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse

from app.api.deps import CurrentUser
from app.core.config import get_settings
from app.core.logging import get_logger
from app.db.session import DbSession, SessionFactory
from app.models import ChatMessage
from app.schemas.chat import ChatMessageRead, ChatRequest, SourceRef
from app.services.chat import service as chat
from app.services.rag import pipeline
from app.services.rag.embeddings import Embedder, get_embedder
from app.services.subjects.service import SubjectNotFoundError, get_subject

router = APIRouter()
log = get_logger(__name__)

SUBJECT_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")


def _sse(event: str, data: Any) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


@router.get("/subjects/{subject_id}/chat", response_model=list[ChatMessageRead])
async def get_chat(
    subject_id: uuid.UUID, user: CurrentUser, session: DbSession
) -> list[ChatMessage]:
    """The subject's whole chat, oldest first."""
    try:
        return await chat.load_chat(session, user, subject_id)
    except SubjectNotFoundError:
        raise SUBJECT_NOT_FOUND from None


@router.delete("/subjects/{subject_id}/chat", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(subject_id: uuid.UUID, user: CurrentUser, session: DbSession) -> None:
    """Delete the subject's chat history. Its notes stay."""
    try:
        await chat.clear_chat(session, user, subject_id)
    except SubjectNotFoundError:
        raise SUBJECT_NOT_FOUND from None


@router.post("/subjects/{subject_id}/chat/stream")
async def chat_stream(
    subject_id: uuid.UUID,
    payload: ChatRequest,
    *,
    user: CurrentUser,
    session: DbSession,
    sessions: SessionFactory,
    embedder: Annotated[Embedder, Depends(get_embedder)],
) -> StreamingResponse:
    """Answer from this subject's notes, remembering its recent messages. Both the question
    and the finished answer are saved to the subject's chat."""
    try:
        subject = await get_subject(session, user, subject_id)
    except SubjectNotFoundError:
        raise SUBJECT_NOT_FOUND from None

    # History first, so it doesn't include the question we're about to save.
    history = await chat.recent_turns(session, subject.id, get_settings().chat_history_messages)
    await chat.add_message(session, subject.id, role="user", content=payload.question)

    result = await pipeline.answer(
        session,
        embedder,
        payload.question,
        user_id=user.id,
        subject_id=subject.id,
        history=history,
    )
    sources = [
        SourceRef(
            id=i + 1,
            chunk_id=s.chunk_id,
            document_id=s.document_id,
            document_title=s.document_title,
            score=s.score,
            preview=s.content[:300],
        ).model_dump(mode="json")
        for i, s in enumerate(result.sources)
    ]

    async def events() -> AsyncIterator[str]:
        yield _sse("sources", sources)
        parts: list[str] = []
        try:
            async for text in result.tokens:
                parts.append(text)
                yield _sse("token", {"text": text})
        except anthropic.APIError as exc:
            log.exception("chat.llm_error")
            yield _sse("error", {"message": f"LLM error: {exc.__class__.__name__}"})
            return
        except Exception:
            # The 200 response has already started, so an HTTP error is no longer possible.
            # Without this, failures like missing API credentials (a TypeError from the SDK)
            # cut the stream silently and the page waits forever.
            log.exception("chat.stream_failed")
            yield _sse("error", {"message": "The assistant is unavailable right now."})
            return

        # Saved only when the answer finished. A failed or cut-off answer leaves just the
        # question in the chat. Own session: the request's may already be closed.
        async with sessions() as save_session:
            await chat.add_message(
                save_session,
                subject.id,
                role="assistant",
                content="".join(parts),
                sources=sources,
            )
        yield _sse("done", {})

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
