# ADR-0002: Core tech stack and monorepo

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

We are building an AI study assistant with a RAG backend and a web UI. The Python ecosystem is
strongest for LLM/RAG work; the UI needs streaming, good DX, and SSR.

## Options considered

- **Backend:** FastAPI (async, Pydantic, OpenAPI out of the box) vs Django (batteries, heavier,
  async less native) vs Node (one language, weaker ML ecosystem).
- **Frontend:** Next.js App Router vs Vite SPA.
- **Repo:** monorepo vs separate repos.

## Decision

- Backend: **FastAPI**, async SQLAlchemy 2.0, Alembic, Pydantic v2, `uv` for dependencies.
- Frontend: **Next.js** (App Router, TypeScript strict, Tailwind), `pnpm`.
- LLM: **Claude** via the official `anthropic` SDK, called only from the backend.
- **Monorepo** with `backend/`, `frontend/`, `docs/`, Docker Compose for local dev.

## Consequences

- Two languages/toolchains; API contract must be kept in sync manually (types file + docs),
  with OpenAPI-based codegen as a possible later improvement.
- Single repo makes cross-cutting changes and shared docs/AI context simple.
