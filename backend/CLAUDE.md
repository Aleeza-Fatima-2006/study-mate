# Backend: FastAPI service

Run from `backend/`. Tooling: `uv` (deps, venv), `ruff` (lint+format), `mypy --strict`, `pytest`.

## Where things go

| Need to... | Put it in |
|---|---|
| Add an endpoint | `app/api/v1/routes/<area>.py`, register in `app/api/v1/router.py` |
| Request/response shape | `app/schemas/<area>.py` |
| Business logic | `app/services/<area>/` |
| Call Claude | a function in `app/services/llm/client.py` (only place that imports `anthropic`) |
| A prompt | `app/services/llm/prompts.py` as `NAME_V<N>` |
| Table/column | `app/models/` + Alembic migration (`/db-migration`) |
| Setting | `app/core/config.py` `Settings` + `.env.example` + docs |

## Request flow (chat)

`POST /api/v1/chat/stream` → `routes/chat.py` → `services/rag/pipeline.answer()` → embed query
(`rag/embeddings.py`) → `rag/retriever.search_chunks()` (pgvector cosine, HNSW) → prompt
(`llm/prompts.py`) → `llm/client.stream_text()` → SSE events `sources`, `token`*, `done`.

## Commands

```bash
uv sync                                   # install
uv run fastapi dev app/main.py            # dev server :8000
uv run pytest -m "not integration" -q     # fast tests (no DB)
uv run pytest                             # all tests (needs make db-up)
uv run ruff check --fix . && uv run ruff format . && uv run mypy app
uv run alembic upgrade head | current | history
```

Details: `docs/architecture/backend.md`, `docs/architecture/rag.md`, `docs/architecture/llm.md`.
