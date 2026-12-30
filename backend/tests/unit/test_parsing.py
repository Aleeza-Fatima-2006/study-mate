"""Turning uploaded files into text, and refusing files we shouldn't trust (ADR-0007)."""

import io
import zipfile

import pytest

from app.services.documents import parsing
from app.services.documents.parsing import (
    UnreadableFileError,
    UnsupportedFileError,
    extract_text,
    file_type_for,
)
from app.services.documents.service import clean_filename
from tests.sample_files import blank_pdf, docx_with, pdf_with_text


def test_pdf_text_and_page_count() -> None:
    parsed = extract_text("lecture.pdf", pdf_with_text("Normal forms remove redundancy"))
    assert parsed.file_type == "pdf"
    assert parsed.pages == 1
    assert "Normal forms remove redundancy" in parsed.text


def test_docx_paragraphs_and_tables() -> None:
    data = docx_with(["Chapter 1", "", "Joins combine rows."], [["Term", "Meaning"], ["PK", "key"]])
    parsed = extract_text("notes.DOCX", data)  # extension case doesn't matter
    assert parsed.file_type == "docx"
    assert parsed.text == "Chapter 1\nJoins combine rows.\nTerm | Meaning\nPK | key"


def test_markdown_and_text_are_utf8_without_bom() -> None:
    assert extract_text("a.md", "\ufeff# Título\n".encode()).text == "# Título"
    assert extract_text("a.markdown", b"x").file_type == "markdown"
    assert extract_text("a.txt", b"  plain  ").text == "plain"


def test_unsupported_extension() -> None:
    with pytest.raises(UnsupportedFileError):
        file_type_for("slides.pptx")
    with pytest.raises(UnsupportedFileError):
        extract_text("no-extension", b"hello")


def test_scanned_pdf_without_text() -> None:
    with pytest.raises(UnreadableFileError, match="scanned PDF"):
        extract_text("scan.pdf", blank_pdf())


def test_empty_text_file() -> None:
    with pytest.raises(UnreadableFileError, match="No text found"):
        extract_text("empty.txt", b" \n\x00 ")


def test_password_protected_pdf() -> None:
    with pytest.raises(UnreadableFileError, match="password"):
        extract_text("locked.pdf", blank_pdf(password="secret"))


@pytest.mark.parametrize(
    ("filename", "data"),
    [
        ("fake.pdf", docx_with(["hi"])),  # a DOCX renamed to .pdf
        ("fake.docx", pdf_with_text("hi")),  # a PDF renamed to .docx
        ("fake.docx", b"PK\x03\x04 not really a zip"),
        ("broken.pdf", b"%PDF-1.4 garbage"),
    ],
)
def test_contents_must_match_the_extension(filename: str, data: bytes) -> None:
    with pytest.raises(UnreadableFileError):
        extract_text(filename, data)


def test_zip_without_word_document() -> None:

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("hello.txt", "hi")
    with pytest.raises(UnreadableFileError, match="real Word document"):
        extract_text("x.docx", buffer.getvalue())


def test_docx_that_unpacks_too_large(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parsing, "MAX_DOCX_UNCOMPRESSED_BYTES", 100)
    with pytest.raises(UnreadableFileError, match="too large"):
        extract_text("big.docx", docx_with(["hi"]))


def test_pdf_with_too_many_pages(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parsing, "MAX_PDF_PAGES", 0)
    with pytest.raises(UnreadableFileError, match="at most 0 pages"):
        extract_text("long.pdf", pdf_with_text("hi"))


def test_non_utf8_text() -> None:
    with pytest.raises(UnreadableFileError, match="UTF-8"):
        extract_text("latin1.txt", "café".encode("latin-1"))


@pytest.mark.parametrize(
    ("raw", "clean"),
    [
        ("C:\\Users\\me\\notes.pdf", "notes.pdf"),
        ("../../etc/passwd.txt", "passwd.txt"),
        ("  week 1.md ", "week 1.md"),
        ("", "upload"),
        (None, "upload"),
    ],
)
def test_clean_filename(raw: str | None, clean: str) -> None:
    assert clean_filename(raw) == clean
