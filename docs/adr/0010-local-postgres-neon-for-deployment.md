# ADR-0010: Local Postgres for development, Neon when we deploy

- **Status:** Accepted
- **Date:** 2027-01-02
- **Deciders:** project owner
- **Supersedes:** [ADR-0009](0009-hosted-postgres-neon.md)

## Context

PostgreSQL 17 + pgvector runs in a Docker container on the developer's PC
([ADR-0002](0002-tech-stack.md), [ADR-0003](0003-pgvector-for-vector-search.md)). ADR-0009
moved development to Neon. It worked, but every query went to another continent: the full test
suite took ~25 minutes instead of ~15 seconds. The owner decided to keep the
local database for now and use a hosted one when the app is deployed.

Forces:

- **Fast, free, offline development:** local Postgres wins.
- **Deployment later:** a free hosted Postgres with pgvector ≥ 0.8 (we use HNSW indexes and
  `hnsw.iterative_scan`, [rag.md](../architecture/rag.md)), with no manual un-pausing.
- **Switching must be cheap:** changing the database should be a configuration change, not
  a code change.

## Options considered

### Option A: local Docker Postgres now, Neon for deployment
- Pros: fast tests and a fast app while developing. Neon's free plan (no card, pgvector,
  wakes from idle on its own) is ready for deployment.
- Cons: dev and production run different Postgres versions (17 locally, 18 on Neon) until the
  Docker image is upgraded.

### Option B: Neon for everything now
- Pros: no database on the PC.
- Cons: tests ~100× slower. The app is slower on every click. Tests share the real database.

### Option C: Supabase for deployment
- Pros: 500 MB free, with pgvector.
- Cons: a free project pauses after a week without use and must be un-paused by hand. The
  direct connection needs IPv6. It bundles services we don't use.

## Decision

**Development uses the local Docker Postgres** (`make db-up`, `DATABASE_URL` unset or pointing
at `localhost:5433`). **Deployment will use Neon** (free plan).
The Neon project used for the ADR-0009 trial was deleted on 2027-01-02, together with the Neon CLI
link and tooling; at deployment we create a fresh project (Postgres 18, pgvector ≥ 0.8) and run
`make migrate` against it.

The code doesn't depend on where the database runs; only `DATABASE_URL` does. To make that a
one-line switch:
- Settings accept a connection string exactly as Neon (or another host) shows it, e.g.
  `postgresql://…?sslmode=require&channel_binding=require`, and convert it for asyncpg
  (`asyncpg_url()` in `backend/app/core/config.py`). TLS stays on.
- Use the host's **direct** connection, not a PgBouncer `-pooler` address: transaction pooling
  breaks asyncpg's prepared statements.
- Migrations reach any database through the same URL: `make migrate`.

## Consequences

- Positive: fast local development. Switching to Neon (or any Postgres with pgvector ≥ 0.8)
  means changing `DATABASE_URL` and running `make migrate`.
- Negative / risks:
  - Postgres 17 locally vs 18 on Neon. We use nothing version-specific; upgrade the Docker
    image to `pgvector/pgvector:pg18` before deploying to test on the same major version.
  - Local data isn't on Neon. Copy it (`pg_dump` / `pg_restore`) at deployment only if it's
    needed.
  - A hosted connection string contains the database password. It goes only in `.env` or the
    host's secret settings.
- Follow-ups at deployment: create a Neon project, set `DATABASE_URL` in the hosting platform,
  run `make migrate`. Consider a separate Neon
  branch for tests and preview deployments.
