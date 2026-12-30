---
paths:
  - "backend/**/*.py"
---

# Backend (Python / FastAPI) rules

- **Layering is strict:** `api/` (HTTP only: parse, validate, call service, shape response) → `services/` (business logic) → `models/` + `db/` (persistence). Routes never build SQL or call the Claude SDK directly.
- **Async all the way:** async SQLAlchemy sessions, `async def` routes, no blocking I/O (`requests`, `time.sleep`, sync file reads of large files) in request paths.
- **Config:** read settings only via `app.core.config.get_settings()`. New setting → add to `Settings`, `.env.example`, and `docs/guides/configuration.md`.
- **Schemas:** request/response models live in `app/schemas/`, never return ORM objects without a `response_model`.
- **Typing:** full type hints; code must pass `mypy --strict`. Prefer `Annotated[..., Depends(...)]` for dependencies.
- **File parsing:** only `app/services/documents/parsing.py` imports `pypdf` / `docx` (ADR-0007). Treat uploads as untrusted: check signature + size before parsing, parse in a worker thread.
- **Embeddings:** only `app/services/rag/embeddings.py` imports `voyageai` (ADR-0008). Tests never call Voyage: use `FakeEmbedder` or a fake client.
- **Passwords:** only `app/services/auth/passwords.py` imports `argon2` (ADR-0005). Never store, log or return a plain password or its hash.
- **Logging:** `get_logger(__name__)` with structured key/values (`log.info("rag.ingested", document_id=...)`). Event names are `area.event`. Never log secrets or full user documents.
- **Errors:** raise `HTTPException` only in `api/`; services raise domain exceptions or let SDK errors propagate.
- **Tests:** every service function gets a unit test in `tests/unit/`; DB-touching tests go in `tests/integration/` and are marked `@pytest.mark.integration`.
- **Style:** ruff (config in `pyproject.toml`) is authoritative; the PostToolUse hook formats automatically.
