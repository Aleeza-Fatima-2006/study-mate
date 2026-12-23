import uuid

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=8000)


class SourceRef(BaseModel):
    id: int  # the [n] citation number used in the answer
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    document_title: str
    score: float
    preview: str
