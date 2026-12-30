import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=8000)


class SourceRef(BaseModel):
    id: int  # the [n] citation number used in the answer
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_title: str
    score: float
    preview: str


class ChatMessageRead(BaseModel):
    """One saved chat message. `sources` is filled for assistant answers only."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    role: Literal["user", "assistant"]
    content: str
    sources: list[SourceRef]
    created_at: datetime
