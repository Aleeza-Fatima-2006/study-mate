# ADR-0007: Parse uploads with pypdf and python-docx; keep only the text

- **Status:** Accepted
- **Date:** 2026-12-30

## Context

Students upload study material (PDF, Word, Markdown) into a subject
([features/subjects-and-semesters.md](../features/subjects-and-semesters.md), Step 6). The RAG
pipeline only needs plain text: it chunks, embeds and stores it like pasted notes. The user
decided to **store only the extracted text, not the original files**.

Forces:

- Pure-Python, permissively licensed, maintained, and typed well enough for `mypy --strict`.
- Uploads are untrusted. A file may be mislabelled, password-protected, a "zip bomb" (a tiny
  DOCX that expands to gigabytes), or a scanned PDF with no text layer.
- Parsing is CPU-bound and must not block the event loop.
- Good-enough text for chunking. Layout-perfect extraction isn't needed yet.

## Options considered

### Option A: pypdf (PDF) + python-docx (DOCX) + UTF-8 decode (Markdown/text)
- Pros: both pure Python, BSD/MIT licensed, widely used, actively maintained. Small dependency
  footprint. pypdf handles encrypted-PDF detection. python-docx reads paragraphs and tables.
- Cons: pypdf's text extraction is weaker on complex layouts (columns, tables). Neither does OCR.

### Option B: pdfplumber / pdfminer.six
- Pros: better layout-aware PDF text, good with tables.
- Cons: slower and heavier, and still no DOCX support, so we'd need python-docx anyway.

### Option C: PyMuPDF
- Pros: fast, excellent extraction, many formats.
- Cons: **AGPL** licence (or a commercial licence), and native binaries.

### Option D: unstructured
- Pros: one library for many formats, with structure-aware elements.
- Cons: very heavy dependency tree, and is often used via a hosted API. Overkill for three formats.

### Option E: docx2txt for Word
- Pros: tiny.
- Cons: unmaintained, no table handling, untyped.

## Decision

We will use **pypdf** for PDF, **python-docx** for DOCX, and a strict UTF-8 decode for `.md`,
`.markdown` and `.txt`, all inside `backend/app/services/documents/parsing.py` (the only module
that imports them). The original bytes are discarded after extraction. Safety rules:

- Check the extension **and** the file's signature (`%PDF-`; a ZIP containing
  `word/document.xml`).
- Size cap (`UPLOAD_MAX_BYTES`, default 10 MB), checked before parsing.
- Cap a DOCX's total uncompressed size before opening it (zip-bomb guard).
- Reject password-protected PDFs, and files with no extractable text (scanned PDFs: no OCR yet).
- Parse in a worker thread.

## Consequences

- Positive: small, permissive dependencies. Uploads reuse the existing ingest path
  (`ingest_text`). No file storage to secure, back up or delete.
- Negative / risks:
  - The original can't be downloaded again from the app.
  - Complex PDF layouts may extract in a jumbled order.
  - Scanned PDFs are rejected.
  - Re-parsing with a better parser later needs the student to upload again.
- Follow-ups: OCR for scanned PDFs. Consider pdfplumber or structure-aware chunking (Phase 3).
  If downloads of originals are wanted, that's a new ADR (object storage).
