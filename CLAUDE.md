# Study Mate

An AI study assistant: users add their study material, and ask questions answered by Claude using
retrieval-augmented generation (RAG) over that material.

**Stack:** FastAPI (Python 3.12, async SQLAlchemy, Alembic) · PostgreSQL 17 + pgvector · Next.js
(App Router, React 19, TypeScript, Tailwind) · Claude API (`anthropic` SDK) · Docker Compose.

## Docs first

`docs/` is the source of truth for context. **Read `docs/README.md` (the docs map) before exploring
source files**, then only the docs relevant to the task. Code tells you *how*; docs tell you *what
and why*. Keep docs current: every behaviour change updates the matching doc and `CHANGELOG.md`
(the Stop hook will remind you).

@docs/README.md

## Repo layout

```
backend/            FastAPI app            -> see backend/CLAUDE.md
  app/api/v1/       HTTP routes (thin)
  app/services/     business logic; llm/ (Claude gateway, prompts), rag/ (chunk, embed, retrieve)
  app/models/       SQLAlchemy models      alembic/  migrations
frontend/           Next.js app            -> see frontend/CLAUDE.md
docs/               architecture, ADRs, API, guides, feature specs, runbooks
infra/              Postgres init scripts
.claude/            settings + hooks, path-scoped rules, skills, subagents (docs/ai/claude-setup.md)
```

## Commands

| Task | Command |
|---|---|
| Install everything | `make setup` (needs `uv`, `pnpm`, Docker) |
| Start DB | `make db-up` (local) · browse: `make pgadmin` (:5050) · deploy: Neon via `DATABASE_URL` (ADR-0010) |
| Migrate | `make migrate` · new: `make revision m="..."` |
| Run backend / frontend | `make backend-dev` (:8000, docs at /docs) · `make frontend-dev` (:3000) |
| Test / lint / format | `make test` · `make lint` · `make format` |
| Single backend test | `cd backend && uv run pytest tests/unit/test_chunking.py -q` |

## Golden rules

1. **Layering:** routes → services → models. Routes never call the DB directly or the Claude SDK.
2. **One LLM gateway:** only `backend/app/services/llm/client.py` calls Claude. Prompts live in
   `services/llm/prompts.py` as versioned constants.
3. **Schema changes only via Alembic migrations**; committed migrations are never edited.
4. **Config via `get_settings()`** (backend) and `src/lib/env.ts` (frontend). New env var → also
   `.env.example` + `docs/guides/configuration.md`.
5. **API contract:** backend `app/schemas/` and `frontend/src/lib/api/types.ts` change together,
   documented in `docs/api/README.md`.
6. **Decisions get ADRs** (`/adr`) when adding dependencies, providers, or changing patterns.
7. **Verify before claiming done:** run the relevant tests and lint; say what you ran.
8. Never read or write `.env`; never put secrets in code or `NEXT_PUBLIC_*` vars.

## Workflows (skills)

- `/new-feature` spec → implement → test → docs
- `/adr` record a decision · `/db-migration` schema change · `/update-docs` sync docs
- Subagents: `code-reviewer` (review the diff), `docs-keeper` (fix doc drift)

## Status

Phases 1–2 built: accounts (cookie login), profile, subjects, private notes (pasted or uploaded
PDF/DOCX/Markdown), a saved chat per subject, semester review. RAG still uses a **fake
embedder**; Voyage AI was chosen (ADR-0008) and is being wired in (Phase 3). Evals are not built yet; see
`docs/roadmap.md`.
