"""Chat about one subject's notes. Streams Server-Sent Events. Requires login.

Event protocol (documented in docs/api/README.md#chat-stream):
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
from app.core.logging import get_logger
from app.db.session import DbSession
from app.schemas.chat import ChatRequest, SourceRef
from app.services.rag import pipeline
from app.services.rag.embeddings import Embedder, get_embedder
from app.services.subjects.service import SubjectNotFoundError, get_subject

router = APIRouter()
log = get_logger(__name__)


def _sse(event: str, data: Any) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


@router.post("/subjects/{subject_id}/chat/stream")
async def chat_stream(
    subject_id: uuid.UUID,
    payload: ChatRequest,
    user: CurrentUser,
    session: DbSession,
    embedder: Annotated[Embedder, Depends(get_embedder)],
) -> StreamingResponse:
    """Answer a question from this subject's notes only. Another student's subject is 404."""
    try:
        subject = await get_subject(session, user, subject_id)
    except SubjectNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found"
        ) from None
    result = await pipeline.answer(
        session, embedder, payload.question, user_id=user.id, subject_id=subject.id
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
        try:
            async for text in result.tokens:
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
        yield _sse("done", {})

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
