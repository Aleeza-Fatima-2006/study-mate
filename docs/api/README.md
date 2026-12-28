---
title: API reference
status: active
last_updated: 2026-12-28
owner: team
---

# API reference

Base URL: `http://localhost:8000/api/v1`. Interactive docs: `http://localhost:8000/docs`
(OpenAPI JSON at `/api/v1/openapi.json`, the authoritative machine-readable contract).

Frontend types mirroring these schemas: `frontend/src/lib/api/types.ts`.

## Health

| Method | Path | Response |
|---|---|---|
| GET | `/health` | `{"status":"ok"}` (liveness) |
| GET | `/health/db` | `{"status":"ok","pgvector":"0.8.x"}` (readiness) |

## Auth

Spec: [features/authentication.md](../features/authentication.md). Login and protected routes
come in later steps.

| Method | Path | Body | Response |
|---|---|---|---|
| POST | `/auth/register` | `RegisterRequest` | `201 UserRead` · `409` email already registered · `422` invalid input |

`RegisterRequest`: `{ email: email(≤320), password: str(8..128), full_name: str(1..200, trimmed) }`
`UserRead`: `{ id: uuid, email, full_name, created_at }`. The email comes back lowercased.
Responses never include the password or its hash.

## Documents

| Method | Path | Body | Response |
|---|---|---|---|
| POST | `/documents` | `DocumentCreate` | `201 DocumentRead` (chunks + embeds the text) |
| GET | `/documents?limit=50&offset=0` | - | `DocumentRead[]` |

`DocumentCreate`: `{ title: str(1..500), text: str, source?: str, metadata?: object }`
`DocumentRead`: `{ id: uuid, title, source, created_at }`

## Chat stream

`POST /chat/stream` body `{ "question": "..." }` → `text/event-stream`:

| Event | Data | When |
|---|---|---|
| `sources` | `SourceRef[]`: `{id, chunk_id, document_id, document_title, score, preview}` | once, first |
| `token` | `{ "text": "..." }` | many |
| `done` | `{}` | once, last |
| `error` | `{ "message": "..." }` | on LLM failure (stream then ends) |

`id` in `SourceRef` is the citation number the model uses (`[1]`, `[2]`, ...).

## Conventions

- Versioned under `/api/v1`; breaking changes go to `/api/v2`.
- Errors: FastAPI default `{"detail": ...}`; validation errors `422`.
- Pagination: `limit` / `offset` for now.
