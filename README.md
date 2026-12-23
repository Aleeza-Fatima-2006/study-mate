# Study Mate

AI study assistant: add your study material, ask questions, get answers grounded in your own notes
with citations. Built with FastAPI, PostgreSQL + pgvector, Next.js and Claude.

## Quick start

Prerequisites: Docker, [uv](https://docs.astral.sh/uv/), Node 22+ with pnpm (`corepack enable`).

```bash
make setup          # install backend + frontend deps, create .env from .env.example
make db-up          # Postgres 17 + pgvector on :5433
make migrate        # create tables
make backend-dev    # http://localhost:8000/docs
make frontend-dev   # http://localhost:3000  (in another terminal)
```

Claude credentials for local dev: `ant auth login` (or set `ANTHROPIC_API_KEY` in `.env`).

Full stack in containers: `docker compose --profile app up --build`.

## Documentation

Everything lives in [`docs/`](docs/README.md): architecture, decisions (ADRs), API reference,
guides and feature specs. Start at [docs/README.md](docs/README.md).

## Working with Claude Code

This repo is set up for [Claude Code](https://claude.com/claude-code): project memory
(`CLAUDE.md`), path-scoped rules, hooks (auto-format, file protection, docs reminders), skills
(`/new-feature`, `/adr`, `/db-migration`, `/update-docs`) and review subagents. See
[docs/ai/claude-setup.md](docs/ai/claude-setup.md).
