---
title: Getting started
status: active
last_updated: 2027-01-02
owner: team
---

# Getting started

## Prerequisites

- Docker + Docker Compose (local Postgres for development; Neon is for deployment, ADR-0010)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (manages Python 3.12+ and deps)
- Node.js 22+ and pnpm (`corepack enable`)
- Claude credentials: `ant auth login` (browser sign-in, Claude Console account), or an API key in
  `ANTHROPIC_API_KEY`

## First run

```bash
make setup         # uv sync + pnpm install + .env from .env.example
make db-up         # local Postgres + pgvector (localhost:5433)
make migrate       # apply migrations
make backend-dev   # http://localhost:8000/docs
make frontend-dev  # http://localhost:3000
```

Check: `curl localhost:8000/api/v1/health/db` → `{"status":"ok","pgvector":"..."}`.

## Try the RAG flow

```bash
curl -X POST localhost:8000/api/v1/documents -H 'Content-Type: application/json' \
  -d '{"title":"Biology notes","text":"Mitochondria produce ATP through cellular respiration."}'
```

Then ask a question in the UI. Note: with the fake embedder, retrieval is not semantic
([rag.md](../architecture/rag.md)).

## Optional

- Browse the database: `make pgadmin`, open http://localhost:5050, expand **Servers → Study Mate
  (local)** and enter the DB password (`studymate` by default; tick *Save password*). Tables are
  under **Databases → studymate → Schemas → public → Tables**.

- `pre-commit install` to run ruff and hygiene checks on commit.
- Full stack in Docker: `docker compose --profile app up --build`.
- Use Neon instead (deployment, ADR-0010): `npm i -g neon@latest && neon login`, then
  `url="$(neon connection-string)" && sed -i '/^DATABASE_URL=/d' .env && echo "DATABASE_URL=$url" >> .env`
  and `make migrate`. Switch back by deleting that `DATABASE_URL` line.
