---
title: Configuration
status: active
last_updated: 2027-01-02
owner: team
---

# Configuration

All configuration is environment-driven. Template: `.env.example` (repo root). Backend reads
it via `backend/app/core/config.py` (`Settings`); frontend via `frontend/src/lib/env.ts`.

## Backend

| Variable | Default | Description |
|---|---|---|
| `ENVIRONMENT` | `local` | `local` · `test` · `staging` · `production` (log format etc.) |
| `DEBUG` | `false` | Debug logging |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | JSON list of allowed origins |
| `DATABASE_URL` | `postgresql+asyncpg://studymate:studymate@localhost:5433/studymate` (local Docker) | The database. Unset = local Docker. For Neon (deployment, ADR-0010) paste Neon's **direct** connection string as shown (`postgresql://…?sslmode=require&channel_binding=require`); it is converted for asyncpg automatically. Contains the DB password: `.env` only |
| `DB_ECHO` | `false` | Log SQL |
| `AUTH_SECRET_KEY` | random per process in local/test; **required** in staging/production | Signs login tokens (ADR-0006). Make one with `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Set it in `.env` so logins survive restarts. Changing it logs everyone out |
| `AUTH_TOKEN_EXPIRE_MINUTES` | `10080` (7 days) | How long a login lasts |
| `AUTH_COOKIE_NAME` | `studymate_session` | Name of the httpOnly session cookie. It's `Secure` (HTTPS only) in staging/production |
| `ANTHROPIC_API_KEY` | - | Read by the SDK; alternative: `ant auth login` |
| `ANTHROPIC_MODEL` | `claude-opus-5-5` | Claude model id |
| `ANTHROPIC_EFFORT` | `medium` | `low` · `medium` · `high` · `xhigh` · `max` |
| `LLM_MAX_TOKENS` | `64000` | Max output tokens per answer (streamed) |
| `EMBEDDING_PROVIDER` | `fake` | Embedding backend. `voyage` is coming in Phase 3 (ADR-0008) |
| `EMBEDDING_DIM` | `1024` | Must match the `chunks.embedding` column |
| `RAG_CHUNK_SIZE` | `1000` | Characters per chunk |
| `RAG_CHUNK_OVERLAP` | `150` | Overlap between chunks |
| `RAG_TOP_K` | `6` | Chunks retrieved per question |
| `UPLOAD_MAX_BYTES` | `10485760` (10 MB) | Largest file accepted by `POST /subjects/{id}/documents/upload`; larger → `413` (ADR-0007). The frontend's own pre-check assumes 10 MB |
| `CHAT_HISTORY_MESSAGES` | `10` | Earlier chat messages sent to Claude with each question (memory for follow-ups). More = better memory, more input tokens. `0` = no memory |

## Docker / database (local development)

Used by `make db-up`, the local Postgres for development.

| Variable | Default |
|---|---|
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | `studymate` |
| `POSTGRES_PORT` | `5433` |
| `PGADMIN_PORT` | `5050` (pgAdmin on http://localhost:5050, `make pgadmin`) |
| `PGADMIN_DEFAULT_EMAIL` / `PGADMIN_DEFAULT_PASSWORD` | `admin@example.com` / `studymate` (required by the image; unused in its desktop mode) |

## Frontend

| Variable | Default | Description |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend base URL (public, shipped to browser) |
