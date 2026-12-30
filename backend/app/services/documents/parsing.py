"""Turn an uploaded file into plain text (ADR-0007). The only module importing pypdf / docx.

Uploads are untrusted. A file can be mislabelled, password-protected, a "zip bomb" or a
scanned PDF with no text, so every check happens here, before anything is stored. These
functions are synchronous and CPU-bound: call them in a worker thread.
"""

import io
import zipfile
from dataclasses import dataclass
from pathlib import PurePath
from typing import Literal

import docx
from pypdf import PdfReader
from pypdf.errors import PdfReadError

FileType = Literal["pdf", "docx", "markdown", "text"]

EXTENSIONS: dict[str, FileType] = {
    ".pdf": "pdf",
    ".docx": "docx",
    ".md": "markdown",
    ".markdown": "markdown",
    ".txt": "text",
}
# A DOCX is a ZIP. Refuse ones that would expand beyond this (zip-bomb guard).
MAX_DOCX_UNCOMPRESSED_BYTES = 100 * 1024 * 1024
MAX_PDF_PAGES = 2000


class UnsupportedFileError(Exception):
    """Not a file type we read. The message is safe to show to the student."""


class UnreadableFileError(Exception):
    """A supported type, but broken, protected or without text. The message is safe to show."""


@dataclass(frozen=True, slots=True)
class ParsedFile:
    text: str
    file_type: FileType
    pages: int | None = None  # PDFs only


def file_type_for(filename: str) -> FileType:
    file_type = EXTENSIONS.get(PurePath(filename).suffix.lower())
    if file_type is None:
        raise UnsupportedFileError("Only PDF, Word (.docx), Markdown (.md) and .txt files work")
    return file_type


def extract_text(filename: str, data: bytes) -> ParsedFile:
    """Plain text from an uploaded file. Raises UnsupportedFileError / UnreadableFileError."""
    file_type = file_type_for(filename)
    if file_type == "pdf":
        parsed = _pdf(data)
    elif file_type == "docx":
        parsed = _docx(data)
    else:
        parsed = ParsedFile(_utf8(data), file_type)

    text = parsed.text.replace("\x00", "").strip()
    if not text:
        hint = (
            " It may be a scanned PDF; text in images can't be read yet."
            if file_type == "pdf"
            else ""
        )
        raise UnreadableFileError(f"No text found in this file.{hint}")
    return ParsedFile(text, parsed.file_type, parsed.pages)


def _pdf(data: bytes) -> ParsedFile:
    if not data.startswith(b"%PDF-"):
        raise UnreadableFileError("This file isn't a real PDF (its contents don't match .pdf)")
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise UnreadableFileError("This PDF is password-protected. Remove the password first")
        if len(reader.pages) > MAX_PDF_PAGES:
            raise UnreadableFileError(f"PDFs can have at most {MAX_PDF_PAGES} pages")
        pages = [page.extract_text() or "" for page in reader.pages]
    except UnreadableFileError:
        raise
    except (PdfReadError, ValueError, KeyError, TypeError) as exc:
        raise UnreadableFileError("This PDF looks damaged and couldn't be read") from exc
    return ParsedFile("\n\n".join(p.strip() for p in pages if p.strip()), "pdf", len(pages))


def _docx(data: bytes) -> ParsedFile:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = set(archive.namelist())
            expanded = sum(info.file_size for info in archive.infolist())
    except zipfile.BadZipFile as exc:
        raise UnreadableFileError(
            "This file isn't a real Word document (its contents don't match .docx)"
        ) from exc
    if "word/document.xml" not in names:
        raise UnreadableFileError(
            "This file isn't a real Word document (its contents don't match .docx)"
        )
    if expanded > MAX_DOCX_UNCOMPRESSED_BYTES:
        raise UnreadableFileError("This Word document is too large once unpacked")

    try:
        document = docx.Document(io.BytesIO(data))
    except Exception as exc:  # python-docx raises many types for broken files
        raise UnreadableFileError("This Word document looks damaged and couldn't be read") from exc

    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text.strip() for cell in row.cells))
    return ParsedFile("\n".join(p for p in parts if p.strip()), "docx")


def _utf8(data: bytes) -> str:
    try:
        return data.decode("utf-8-sig")  # -sig: drop a byte-order mark if there is one
    except UnicodeDecodeError as exc:
        raise UnreadableFileError(
            "This file isn't UTF-8 text. Save it as UTF-8 and try again"
        ) from exc
