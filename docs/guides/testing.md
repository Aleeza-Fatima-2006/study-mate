---
title: Testing
status: active
last_updated: 2026-12-07
owner: team
---

# Testing

## Backend (pytest)

| Kind | Location | Needs | Run |
|---|---|---|---|
| Unit | `backend/tests/unit/` | nothing | `uv run pytest -m "not integration"` |
| Integration | `backend/tests/integration/` (mark `@pytest.mark.integration`) | `make db-up` | `uv run pytest -m integration` |

- `asyncio_mode = auto`: write `async def test_...` directly.
- Never call the real Claude API in tests: fake `services/llm/client.stream_text` (monkeypatch)
  and use `FakeEmbedder`.
- `tests/conftest.py` sets `ENVIRONMENT=test` before importing the app.

## Frontend

Not set up yet. Planned: Vitest + Testing Library for components, Playwright for e2e.

## LLM / RAG evaluation (planned)

Unit tests can't tell whether answers are good. Plan: a golden set of questions over sample
study material, measuring retrieval recall@k and answer faithfulness / citation correctness.
Run before changing prompts, chunking, embeddings, model or effort.
