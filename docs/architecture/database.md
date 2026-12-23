---
title: Database
status: active
last_updated: 2026-12-07
owner: team
---

# Database

PostgreSQL 17 with the `vector` extension (image `pgvector/pgvector:pg17`). Migrations with Alembic
(`backend/alembic/`), async engine (asyncpg).

## Schema

```mermaid
erDiagram
  documents ||--o{ chunks : has
  documents {
    uuid id PK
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
| `documents` | One ingested source (notes, a PDF, ...) | `metadata` JSONB for source-specific fields |
| `chunks` | Retrieval unit: a piece of a document + its embedding | `ON DELETE CASCADE` from documents |

## Indexes

| Index | Definition | Why |
|---|---|---|
| `ix_chunks_document_id` | btree(document_id) | Fetch/delete a document's chunks |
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

Rules: see `.claude/rules/database.md`. Workflow: `/db-migration`.
