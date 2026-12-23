---
title: Configuration
status: active
last_updated: 2026-12-07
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
| `DATABASE_URL` | `postgresql+asyncpg://studymate:studymate@localhost:5433/studymate` | Async DSN |
| `DB_ECHO` | `false` | Log SQL |
| `ANTHROPIC_API_KEY` | - | Read by the SDK; alternative: `ant auth login` |
| `ANTHROPIC_MODEL` | `claude-opus-5-5` | Claude model id |
| `ANTHROPIC_EFFORT` | `medium` | `low` · `medium` · `high` · `xhigh` · `max` |
| `LLM_MAX_TOKENS` | `64000` | Max output tokens per answer (streamed) |
| `EMBEDDING_PROVIDER` | `fake` | Embedding backend (ADR-0004) |
| `EMBEDDING_DIM` | `1024` | Must match the `chunks.embedding` column |
| `RAG_CHUNK_SIZE` | `1000` | Characters per chunk |
| `RAG_CHUNK_OVERLAP` | `150` | Overlap between chunks |
| `RAG_TOP_K` | `6` | Chunks retrieved per question |

## Docker / database

| Variable | Default |
|---|---|
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | `studymate` |
| `POSTGRES_PORT` | `5433` |

## Frontend

| Variable | Default | Description |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Backend base URL (public, shipped to browser) |
