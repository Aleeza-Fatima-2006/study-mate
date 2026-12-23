---
title: Architecture overview
status: active
last_updated: 2026-12-07
owner: team
---

# Architecture overview

## System

```mermaid
flowchart LR
  U[Browser] -->|HTTP / SSE| FE[Next.js frontend :3000]
  FE -->|REST + SSE /api/v1| BE[FastAPI backend :8000]
  BE -->|SQLAlchemy async| DB[(PostgreSQL 17 + pgvector)]
  BE -->|anthropic SDK, streaming| C[Claude API]
  BE -->|Embedder protocol| E[Embedding provider<br/>TBD - ADR-0004]
```

- **Frontend** renders UI and streams answers. It never holds secrets or calls Claude directly.
- **Backend** owns all business logic: ingestion, retrieval, prompting, and calls to Claude.
- **PostgreSQL** stores both relational data and vectors (pgvector), one database to operate
  ([ADR-0003](../adr/0003-pgvector-for-vector-search.md)).

## Main flows

**Ingest:** `POST /documents` → chunk text → embed chunks → store `documents` + `chunks`.

**Ask:** `POST /chat/stream` → embed question → top-k cosine search over `chunks` → build prompt
with sources → stream Claude's answer token-by-token (SSE) with citation numbers.

Details: [rag.md](rag.md), [llm.md](llm.md), [api](../api/README.md).

## Repo structure

Monorepo: `backend/`, `frontend/`, `docs/`, `infra/`, `.claude/`. Each app is independently
buildable (own Dockerfile, own dependency manager). See root `CLAUDE.md` for the layout.

## Cross-cutting principles

- Async I/O end-to-end in the backend.
- Config only from environment (12-factor); `.env.example` documents every variable.
- Structured JSON logs (`structlog`) with `area.event` names.
- Docs-first: decisions in ADRs, behaviour in architecture docs, contract in `api/`.
