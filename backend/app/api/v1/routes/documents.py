from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy import select

from app.db.session import DbSession
from app.models import Document
from app.schemas.documents import DocumentCreate, DocumentRead
from app.services.rag.embeddings import Embedder, get_embedder
from app.services.rag.ingest import ingest_text

router = APIRouter()


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def create_document(
    payload: DocumentCreate,
    session: DbSession,
    embedder: Annotated[Embedder, Depends(get_embedder)],
) -> Document:
    """Ingest raw text: chunk, embed and store it for retrieval."""
    return await ingest_text(
        session,
        embedder,
        title=payload.title,
        text=payload.text,
        source=payload.source,
        metadata=payload.metadata,
    )


@router.get("", response_model=list[DocumentRead])
async def list_documents(session: DbSession, limit: int = 50, offset: int = 0) -> list[Document]:
    stmt = select(Document).order_by(Document.created_at.desc()).limit(limit).offset(offset)
    return list((await session.scalars(stmt)).all())
