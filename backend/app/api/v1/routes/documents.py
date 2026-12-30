"""A student's notes. Notes live inside a subject; another student's are always 404."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status

from app.api.deps import CurrentUser
from app.core.config import get_settings
from app.db.session import DbSession
from app.models import Document
from app.schemas.documents import DocumentCreate, DocumentRead
from app.services.documents import service
from app.services.documents.parsing import UnreadableFileError, UnsupportedFileError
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


def _too_large() -> HTTPException:
    limit_mb = get_settings().upload_max_bytes / (1024 * 1024)
    return HTTPException(
        status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        detail=f"Files can be at most {limit_mb:g} MB",
    )


def reject_huge_uploads(request: Request) -> None:
    """Refuse an obviously too-large upload from its Content-Length, before the body is read.
    (Uploads without a usable Content-Length are still checked after reading, below.)"""
    declared = request.headers.get("content-length", "")
    multipart_overhead = 64 * 1024
    if declared.isdigit() and int(declared) > get_settings().upload_max_bytes + multipart_overhead:
        raise _too_large()


@router.post(
    "/subjects/{subject_id}/documents/upload",
    response_model=DocumentRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(reject_huge_uploads)],
)
async def upload_document(
    subject_id: uuid.UUID,
    file: Annotated[UploadFile, File(description="PDF, DOCX, Markdown or .txt")],
    *,
    title: Annotated[str | None, Form(max_length=500)] = None,
    user: CurrentUser,
    session: DbSession,
    embedder: Annotated[Embedder, Depends(get_embedder)],
) -> Document:
    """Upload a file as a note. Only its extracted text is kept, not the file (ADR-0007)."""
    limit = get_settings().upload_max_bytes
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise _too_large()
    try:
        return await service.add_uploaded_document(
            session,
            embedder,
            user,
            subject_id,
            filename=file.filename or "upload",
            data=data,
            title=(title or "").strip() or None,
        )
    except SubjectNotFoundError:
        raise SUBJECT_NOT_FOUND from None
    except UnsupportedFileError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=str(exc)
        ) from None
    except UnreadableFileError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
        ) from None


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
