---
title: Runbooks
status: active
last_updated: 2026-12-07
owner: team
---

# Runbooks

Step-by-step operational procedures. One file per procedure, named after the task.

## Local database

| Task | Steps |
|---|---|
| Reset local DB (data loss) | `docker compose down -v && make db-up && make migrate` |
| Open psql | `docker compose exec db psql -U studymate -d studymate` |
| Check pgvector | `SELECT extversion FROM pg_extension WHERE extname='vector';` |
| Rollback last migration | `cd backend && uv run alembic downgrade -1` |

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `ConnectionResetError` during `make migrate` | Port mapping points at the wrong container port. Postgres listens on **5432 inside** the container; only the host side is configurable: `"${POSTGRES_PORT}:5432"`. Recreate with `docker compose up -d db`. |
| Port already in use on `make db-up` | A local Postgres owns 5432. Use host port 5433 (`POSTGRES_PORT` + `DATABASE_URL` in `.env`). |

## Planned runbooks

- Re-embedding all chunks after an embedding model change
- Deploy / rollback
- Rotating the Anthropic API key
