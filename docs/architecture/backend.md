---
title: Backend architecture
status: active
last_updated: 2026-12-28
owner: team
---

# Backend architecture

FastAPI, Python 3.12+, async SQLAlchemy 2.0 + asyncpg, Alembic, Pydantic v2 settings, structlog.
Dependencies managed by `uv` (`backend/pyproject.toml`).

## Layers

| Layer | Path | Responsibility | May import |
|---|---|---|---|
| API | `app/api/v1/routes/` | HTTP: validate input, call service, shape response, map errors | schemas, services, db.session, api.deps |
| API deps | `app/api/deps.py` | Shared route dependencies: `CurrentUser` (logged-in user from the session cookie, else 401) | services, db.session |
| Schemas | `app/schemas/` | Pydantic request/response contracts | - |
| Services | `app/services/` | Business logic, orchestration, external calls | models, core |
| Models | `app/models/` | SQLAlchemy ORM tables | core |
| Core | `app/core/` | Settings, logging | - |
| DB | `app/db/` | Engine, session factory, `DbSession` dependency | core |

Services that need external providers (Claude, embeddings) receive them through small interfaces
(`Embedder` protocol) or a single gateway module (`services/llm/client.py`), so they can be faked
in tests.

## Conventions

- App factory `create_app()` in `app/main.py`; routers versioned under `/api/v1`.
- One DB session per request (`DbSession` dependency); services commit explicitly. Work that
  outlives the request (saving a streamed chat answer) opens its own session from the
  `SessionFactory` dependency (`app/db/session.py`), which tests override.
- Dependencies via `Annotated[T, Depends(...)]`.
- A route that needs the logged-in user takes `user: CurrentUser` (`app/api/deps.py`). A whole
  router can require login via `dependencies=[Depends(get_current_user)]` in `router.py` (`/chat` does). Auth: `services/auth/` (ADR-0005, ADR-0006).
- Settings cached via `get_settings()`; tests override env before import (`tests/conftest.py`).

## Adding an endpoint (checklist)

1. Schema in `app/schemas/`. 2. Service function in `app/services/`. 3. Route in
`app/api/v1/routes/`, register in `router.py`. 4. Tests. 5. Document in `docs/api/README.md`.
