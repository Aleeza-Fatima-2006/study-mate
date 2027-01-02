---
title: Getting started
status: active
last_updated: 2027-01-02
owner: team
---

# Getting started

## Prerequisites

- A free [Neon](https://neon.com) account for the database (ADR-0009). Docker is only needed
  for the optional offline database
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (manages Python 3.12+ and deps)
- Node.js 22+ and pnpm (`corepack enable`)
- Claude credentials: `ant auth login` (browser sign-in, Claude Console account), or an API key in
  `ANTHROPIC_API_KEY`

## First run

```bash
make setup         # uv sync + pnpm install + .env from .env.example
npm i -g neon@latest && neon login      # Neon CLI (ADR-0009)
neon link --org-id <org> --project-id <project> --no-env-pull   # writes .neon (git-ignored)
echo "DATABASE_URL=$(neon connection-string)" >> .env   # direct (non-pooled) URL, stays private
make migrate       # creates the pgvector extension and all tables on Neon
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

- `pre-commit install` to run ruff and hygiene checks on commit.
- Full stack in Docker: `docker compose --profile app up --build`.
- Offline database instead of Neon: `make db-up`, and leave `DATABASE_URL` unset.
