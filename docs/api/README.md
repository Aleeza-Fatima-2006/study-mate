---
title: API reference
status: active
last_updated: 2026-12-29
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

Spec: [features/authentication.md](../features/authentication.md). Sessions:
[ADR-0006](../adr/0006-session-tokens.md).

| Method | Path | Body | Response |
|---|---|---|---|
| POST | `/auth/register` | `RegisterRequest` | `201 UserRead` · `409` email already registered · `422` invalid input |
| POST | `/auth/login` | `LoginRequest` | `200 UserRead` + `Set-Cookie: studymate_session=<JWT>; HttpOnly; SameSite=Lax` · `401` "Incorrect email or password" |
| GET | `/auth/me` | - | `200 UserRead` · `401` "Not logged in" |
| POST | `/auth/logout` | - | `204`, clears the cookie |

The session is the `studymate_session` cookie, which only the backend can read or clear.
Browsers must send requests with `credentials: "include"`, and the page's origin must be in
`CORS_ORIGINS`. Login gives the same `401` for an unknown email and a wrong password.

`RegisterRequest`: `{ email: email(≤320), password: str(8..128), full_name: str(1..200, trimmed) }`
`LoginRequest`: `{ email: str, password: str }`
`UserRead`: `{ id: uuid, email, full_name, created_at }`. The email comes back lowercased.
Responses never include the password or its hash.

## Profile

Requires login (`401` otherwise).

| Method | Path | Body | Response |
|---|---|---|---|
| GET | `/profile` | - | `200 ProfileRead` |
| PATCH | `/profile` | `ProfileUpdate` | `200 ProfileRead` · `422` invalid input |

`ProfileRead`: `{ email, full_name, university: str|null, degree: str|null, semester: int(1..12)|null, interests: str[] }`
`ProfileUpdate`: any subset of `{ full_name: str(1..200), university: str(≤200)|null, degree: str(≤200)|null, semester: int(1..12)|null, interests: str(1..50)[] (≤20) }`.
Only the fields sent are changed, and `null` clears a field. Text is trimmed, blank
university/degree become `null`, and interests are deduplicated ignoring case. Email can't be
changed here (unknown fields are ignored).

## Subjects

Requires login. Another student's subject is always `404 "Subject not found"`: we never confirm
that it exists.

| Method | Path | Body | Response |
|---|---|---|---|
| GET | `/subjects` | - | `SubjectRead[]`: self-study first, then newest semester first, then by name |
| POST | `/subjects` | `SubjectCreate` | `201 SubjectRead` · `409` duplicate name in that group · `409` "Set your current semester on your profile first" (for `semester` kind) · `422` |
| GET | `/subjects/{id}` | - | `SubjectRead` · `404` |
| PATCH | `/subjects/{id}` | `SubjectUpdate` | `SubjectRead` · `404` · `409` duplicate |
| DELETE | `/subjects/{id}` | - | `204`. Also deletes its notes and chat · `404` |

`SubjectCreate`: `{ name: str(1..200, trimmed), kind: "semester" | "self_study" }`. A
`semester` subject gets the profile's current semester.
`SubjectUpdate`: `{ name }`
`SubjectRead`: `{ id, name, kind, semester: int|null, archived: bool, group: "current" | "self_study" | "previous", created_at }`.
`group` is worked out per request: `current` means the subject's semester is the profile's
semester.

## Documents (notes)

Requires login. A note belongs to one subject of one student. Another student's subject or note
is `404` ("Subject not found" / "Document not found").

| Method | Path | Body | Response |
|---|---|---|---|
| POST | `/subjects/{id}/documents` | `DocumentCreate` | `201 DocumentRead` (chunks + embeds the text) · `404` |
| GET | `/subjects/{id}/documents` | - | `DocumentRead[]`, newest first · `404` |
| DELETE | `/documents/{id}` | - | `204`, removes the note and its chunks · `404` |

`DocumentCreate`: `{ title: str(1..500), text: str, source?: str, metadata?: object }`
`DocumentRead`: `{ id: uuid, subject_id: uuid, title, source, created_at }`

The old open `GET/POST /documents` endpoints are removed.

## Chat stream

`POST /subjects/{id}/chat/stream` body `{ "question": "..." }` → `text/event-stream`.
Answers come **only from that subject's notes**. Requires login (`401`), and another
student's subject is `404`. The old `POST /chat/stream` is removed. Saved history and memory
come in Phase 2 Step 4.


| Event | Data | When |
|---|---|---|
| `sources` | `SourceRef[]`: `{id, chunk_id, document_id, document_title, score, preview}` | once, first |
| `token` | `{ "text": "..." }` | many |
| `done` | `{}` | once, last |
| `error` | `{ "message": "..." }` | on any failure after the stream started, e.g. LLM error or missing API credentials ("The assistant is unavailable right now."). The stream then ends |

`id` in `SourceRef` is the citation number the model uses (`[1]`, `[2]`, ...).

## Conventions

- Versioned under `/api/v1`; breaking changes go to `/api/v2`.
- Errors: FastAPI default `{"detail": ...}`; validation errors `422`.
- Pagination: `limit` / `offset` for now.
