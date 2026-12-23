"""Chat endpoint. Streams Server-Sent Events.

Event protocol (documented in docs/api/README.md#chat-stream):
  event: sources  data: [SourceRef, ...]     (once, first)
  event: token    data: {"text": "..."}       (many)
  event: done     data: {}                    (once, last)
  event: error    data: {"message": "..."}    (on failure)
"""

import json
from collections.abc import AsyncIterator
from typing import Annotated, Any

import anthropic
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.core.logging import get_logger
from app.db.session import DbSession
from app.schemas.chat import ChatRequest, SourceRef
from app.services.rag import pipeline
from app.services.rag.embeddings import Embedder, get_embedder

router = APIRouter()
log = get_logger(__name__)


def _sse(event: str, data: Any) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


@router.post("/stream")
async def chat_stream(
    payload: ChatRequest,
    session: DbSession,
    embedder: Annotated[Embedder, Depends(get_embedder)],
) -> StreamingResponse:
    result = await pipeline.answer(session, embedder, payload.question)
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
        yield _sse("done", {})

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
