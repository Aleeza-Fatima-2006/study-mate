"""Uploading files as notes: only the extracted text is kept, and only into your own subjects."""

import uuid

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import get_settings
from app.models import Chunk, Document
from tests.integration.helpers import create_subject, login_new_user
from tests.sample_files import docx_with, pdf_with_text

pytestmark = pytest.mark.integration


def upload_url(subject_id: str) -> str:
    return f"/api/v1/subjects/{subject_id}/documents/upload"


async def test_upload_markdown_keeps_text_and_metadata(
    api: AsyncClient, sessions: async_sessionmaker[AsyncSession]
) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    response = await api.post(
        upload_url(subject_id),
        files={"file": ("week 1.md", b"# Joins\nInner joins keep matches.", "text/markdown")},
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["title"] == "week 1"  # file name without the extension
    assert body["source"] == "week 1.md"

    async with sessions() as s:
        document = await s.get(Document, uuid.UUID(body["id"]))
        assert document is not None
        text = "# Joins\nInner joins keep matches."
        assert document.metadata_["file_type"] == "markdown"
        assert document.metadata_["characters"] == len(text)
        chunks = await s.scalars(select(Chunk.content).where(Chunk.document_id == document.id))
        assert "".join(chunks) == text


async def test_upload_docx_and_pdf_with_custom_title(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    docx_response = await api.post(
        upload_url(subject_id),
        files={"file": ("ch1.docx", docx_with(["Keys identify rows."]), "")},
        data={"title": "  Chapter 1  "},
    )
    assert docx_response.status_code == 201, docx_response.text
    assert docx_response.json()["title"] == "Chapter 1"

    pdf_response = await api.post(
        upload_url(subject_id), files={"file": ("slides.pdf", pdf_with_text("Indexes"), "")}
    )
    assert pdf_response.status_code == 201, pdf_response.text

    listed = (await api.get(f"/api/v1/subjects/{subject_id}/documents")).json()
    assert sorted(d["source"] for d in listed) == ["ch1.docx", "slides.pdf"]


async def test_upload_errors(api: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    unsupported = await api.post(upload_url(subject_id), files={"file": ("a.pptx", b"x", "")})
    assert unsupported.status_code == 415

    mislabelled = await api.post(upload_url(subject_id), files={"file": ("a.pdf", b"hello", "")})
    assert mislabelled.status_code == 422
    assert "real PDF" in mislabelled.json()["detail"]

    monkeypatch.setattr(get_settings(), "upload_max_bytes", 10)
    too_big = await api.post(upload_url(subject_id), files={"file": ("a.txt", b"x" * 11, "")})
    assert too_big.status_code == 413

    assert (await api.get(f"/api/v1/subjects/{subject_id}/documents")).json() == []


async def test_cannot_upload_into_another_students_subject(api: AsyncClient) -> None:
    await login_new_user(api)
    subject_id = await create_subject(api)

    await login_new_user(api)  # student B
    response = await api.post(upload_url(subject_id), files={"file": ("a.md", b"hi", "")})
    assert response.status_code == 404


async def test_upload_needs_login(api: AsyncClient) -> None:
    response = await api.post(upload_url(str(uuid.uuid4())), files={"file": ("a.md", b"hi", "")})
    assert response.status_code == 401
