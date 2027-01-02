---
title: Database
status: active
last_updated: 2027-01-02
owner: team
---

# Database

PostgreSQL 17 with the `vector` extension (image `pgvector/pgvector:pg17`). Migrations with Alembic
(`backend/alembic/`), async engine (asyncpg).

## Hosting

**Development:** local Docker Postgres 17 + pgvector (`make db-up`, localhost:5433).
**Deployment (later):** **Neon** (serverless Postgres + pgvector ≥ 0.8, free plan; ADR-0010).
A new project is created at deployment, reached with `DATABASE_URL` over TLS. Use the direct (non-pooler) host. Docker
Compose Postgres (`make db-up`) is an optional offline setup. After a few idle minutes
Neon's compute sleeps, so the first query afterwards takes a little longer;
`pool_pre_ping=True` (`backend/app/db/session.py`) replaces connections Neon has dropped.

## Browsing the data

`make pgadmin` starts pgAdmin (profile `tools` in `docker-compose.yml`) on
http://localhost:5050, pre-connected to the local database via `infra/pgadmin/servers.json`.
It runs in desktop mode (no pgAdmin login) and is bound to 127.0.0.1 only. Local development
only; never expose it.

## Schema

```mermaid
erDiagram
  users {
    uuid id PK
    varchar email UK
    varchar hashed_password
    varchar full_name
    varchar university
    varchar degree
    smallint semester
    varchar_array interests
    timestamptz created_at
    timestamptz updated_at
  }
  users ||--o{ subjects : studies
  subjects {
    uuid id PK
    uuid user_id FK
    varchar name
    varchar kind
    smallint semester
    boolean archived
    timestamptz created_at
    timestamptz updated_at
  }
  documents ||--o{ chunks : has
  subjects ||--o{ chat_messages : "has chat"
  chat_messages {
    uuid id PK
    uuid subject_id FK
    varchar role
    text content
    jsonb sources
    timestamptz created_at
  }
  users ||--o{ documents : owns
  subjects ||--o{ documents : contains
  documents {
    uuid id PK
    uuid user_id FK
    uuid subject_id FK
    varchar title
    varchar source
    jsonb metadata
    timestamptz created_at
    timestamptz updated_at
  }
  chunks {
    uuid id PK
    uuid document_id FK
    int chunk_index
    text content
    vector_1024 embedding
    jsonb metadata
    timestamptz created_at
    timestamptz updated_at
  }
```

| Table | Purpose | Notes |
|---|---|---|
| `documents` | One note of a student, inside one subject (pasted text, or the text extracted from an uploaded file; the file itself is never stored) | `user_id` and `subject_id` NOT NULL, `ON DELETE CASCADE` from both. `user_id` repeats the subject's owner on purpose, as a second filter in retrieval. `metadata` JSONB for source-specific fields (uploads: `filename`, `file_type`, `bytes`, `pages`, `characters`) |
| `chunks` | Retrieval unit: a piece of a document + its embedding | `ON DELETE CASCADE` from documents |
| `chat_messages` | One message of a subject's chat (one chat per subject) | `role` is `user` or `assistant` (CHECK). `sources` is a JSONB list of the cited SourceRefs (assistant only). `ON DELETE CASCADE` from subjects |
| `users` | A student account plus their academic profile | `email` unique, stored lowercased by the auth service; only a password hash is stored, never the password. Profile columns (`university`, `degree`, `semester` 1–12 via `ck_users_semester_range`, `interests` text array, default `{}`) are optional |

| `subjects` | A subject a student studies | `kind` is `semester` (has a `semester` 1–12, copied from the profile at creation) or `self_study` (no semester), enforced by `ck_subjects_semester_matches_kind`. `archived` = kept after a semester review. `ON DELETE CASCADE` from users |



## Indexes

| Index | Definition | Why |
|---|---|---|
| `uq_users_email` | unique(email) | One account per email; fast lookup at login |
| `ix_subjects_user_id` | btree(user_id) | List a student's subjects |
| `uq_subjects_user_group_name` | unique(user_id, kind, coalesce(semester, 0), lower(name)) | No duplicate subject name (ignoring case) within one group, e.g. semester 3 or self-study |
| `ix_documents_user_id` | btree(user_id) | Ownership checks |
| `ix_documents_subject_id` | btree(subject_id) | A subject's notes; retrieval filter |
| `ix_chunks_document_id` | btree(document_id) | Fetch/delete a document's chunks |
| `ix_chat_messages_subject_id_created_at` | btree(subject_id, created_at) | Load a chat in order; fetch its last N messages |
| `ix_chunks_embedding_hnsw` | `hnsw (embedding vector_cosine_ops)`, m=16, ef_construction=64 | ANN cosine search |

Query-time recall/speed trade-off: `SET hnsw.ef_search = N` (default 40).

## Embedding dimension

`chunks.embedding` is `vector(1024)`, matching `EMBEDDING_DIM`. Changing the embedding model
or dimension requires: ADR → migration altering the column (and rebuilding the index) →
re-embedding all chunks.

## Migrations

| Rev | File | Change |
|---|---|---|
| 0001 | `20261207_0001_initial_rag_schema.py` | vector extension, documents, chunks, HNSW index |
| 0002 | `20261223_0002_create_users.py` | users table (auth) |
| 0003 | `20261229_0003_add_profile_columns_to_users.py` | profile columns on users + semester CHECK |
| 0004 | `20261229_0004_create_subjects_table.py` | subjects table, its CHECKs and indexes |
| 0005 | `20261229_0005_link_documents_to_users_and_subjects.py` | documents.user_id / subject_id (NOT NULL, FKs, indexes). **Deletes ownerless pre-Phase-2 documents**; downgrade can't restore them |
| 0006 | `20261230_0006_create_chat_messages_table.py` | chat_messages table + index |

Rules: see `.claude/rules/database.md`. Workflow: `/db-migration`.

Autogenerate ignores indexes listed in `RAW_SQL_INDEXES` (`backend/alembic/env.py`): indexes
created with raw SQL, like the HNSW index, that the models can't describe. Without that list,
every autogenerated migration would try to drop them. Add new raw-SQL indexes there.
