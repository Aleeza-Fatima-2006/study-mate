"""A student's notes. Notes live inside a subject; another student's are always 404."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser
from app.db.session import DbSession
from app.models import Document
from app.schemas.documents import DocumentCreate, DocumentRead
from app.services.documents import service
from app.services.documents.service import DocumentNotFoundError
from app.services.rag.embeddings import Embedder, get_embedder
from app.services.subjects.service import SubjectNotFoundError

router = APIRouter()

SUBJECT_NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")


@router.post(
    "/subjects/{subject_id}/documents",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_document(
    subject_id: uuid.UUID,
    payload: DocumentCreate,
    user: CurrentUser,
    session: DbSession,
    embedder: Annotated[Embedder, Depends(get_embedder)],
) -> Document:
    """Add pasted text as a note: it is chunked, embedded and stored for this subject's chat."""
    try:
        return await service.add_text_document(
            session,
            embedder,
            user,
            subject_id,
            title=payload.title,
            text=payload.text,
            source=payload.source,
            metadata=payload.metadata,
        )
    except SubjectNotFoundError:
        raise SUBJECT_NOT_FOUND from None


@router.get("/subjects/{subject_id}/documents", response_model=list[DocumentRead])
async def list_documents(
    subject_id: uuid.UUID, user: CurrentUser, session: DbSession
) -> list[Document]:
    try:
        return await service.list_documents(session, user, subject_id)
    except SubjectNotFoundError:
        raise SUBJECT_NOT_FOUND from None


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(document_id: uuid.UUID, user: CurrentUser, session: DbSession) -> None:
    try:
        await service.delete_document(session, user, document_id)
    except DocumentNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Document not found"
        ) from None
