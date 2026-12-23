---
title: Documentation map
status: active
last_updated: 2026-12-07
owner: team
---

# Study Mate docs

Start here. This page is the index for humans and AI assistants: find the doc for your task, read
it, then go to the code it points to.

## Index

| Area | Doc | Read when... |
|---|---|---|
| Overview | [architecture/overview.md](architecture/overview.md) | You're new, or need the big picture |
| Backend | [architecture/backend.md](architecture/backend.md) | Touching FastAPI, services, layering |
| Frontend | [architecture/frontend.md](architecture/frontend.md) | Touching Next.js pages/components |
| Database | [architecture/database.md](architecture/database.md) | Tables, indexes, migrations, pgvector |
| RAG | [architecture/rag.md](architecture/rag.md) | Chunking, embeddings, retrieval, ingestion |
| LLM | [architecture/llm.md](architecture/llm.md) | Claude usage, prompts, streaming, cost |
| API | [api/README.md](api/README.md) | Endpoints, request/response, SSE protocol |
| Decisions | [adr/README.md](adr/README.md) | Why something is the way it is |
| Setup | [guides/getting-started.md](guides/getting-started.md) | First run |
| Config | [guides/configuration.md](guides/configuration.md) | Env vars and settings |
| Conventions | [guides/conventions.md](guides/conventions.md) | Code style, naming, git, PRs |
| Testing | [guides/testing.md](guides/testing.md) | Writing/running tests |
| Features | [features/](features/) | Specs of planned/implemented features |
| Ops | [runbooks/README.md](runbooks/README.md) | Operational procedures |
| AI tooling | [ai/claude-setup.md](ai/claude-setup.md) | How Claude Code is configured here |
| Plan | [roadmap.md](roadmap.md) | What's next |
| Terms | [glossary.md](glossary.md) | Domain and RAG vocabulary |

## When to update which doc

| You changed... | Update |
|---|---|
| An endpoint, request/response schema, or SSE event | `api/README.md` (+ `frontend/src/lib/api/types.ts`) |
| A model / migration | `architecture/database.md` |
| Chunking, embeddings, retrieval, ingestion | `architecture/rag.md` |
| A prompt, model, effort, streaming/caching behaviour | `architecture/llm.md` |
| A setting / env var | `guides/configuration.md` + `.env.example` |
| Layering, folder structure, a pattern | `architecture/backend.md` or `frontend.md` (+ CLAUDE.md / rules if conventions changed) |
| A significant technical choice | New ADR in `adr/` |
| A user-facing feature | Its spec in `features/` |
| Anything notable | `CHANGELOG.md` → `[Unreleased]` |

## Doc conventions

- **Front matter** on every doc: `title`, `status` (`draft` · `active` · `implemented` ·
  `deprecated`), `last_updated` (YYYY-MM-DD), `owner`.
- **One topic per file**, kebab-case names. Short sections, tables over prose where it helps.
- **What & why, then where:** explain intent and constraints, link to source paths for the how.
  Avoid long code blocks that go stale.
- **ADRs** are immutable once accepted; supersede instead of editing.
- **Feature specs** start from [features/_template.md](features/_template.md).
- Diagrams: Mermaid in Markdown (renders on GitHub, diffable).
