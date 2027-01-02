# ADR-0009: Host the database on Neon (free plan)

- **Status:** Superseded by ADR-0010
- **Date:** 2027-01-02
- **Deciders:** project owner

## Context

Until now PostgreSQL 17 + pgvector ran in a Docker container on the developer's PC
([ADR-0002](0002-tech-stack.md), [ADR-0003](0003-pgvector-for-vector-search.md)). The owner
does not want the data to live on their PC, and wants a free online database instead.

Forces:

- **Free** with no credit card. Enough room for a student's notes (hundreds of MB).
- **Postgres with pgvector ≥ 0.8**: we use HNSW indexes and `hnsw.iterative_scan`
  ([rag.md](../architecture/rag.md)).
- **No babysitting:** it should not need manual un-pausing.
- **Works with our stack unchanged:** async SQLAlchemy + asyncpg + Alembic.

## Options considered

### Option A: Neon, free plan
- Pros: serverless Postgres. Free with no card, and about 0.5 GB per project. pgvector is
  supported. Compute sleeps after ~5 minutes idle and wakes by itself in well under a second.
  Plain Postgres with a connection string. Branches (copies of the database) could serve tests.
- Cons: the first query after a sleep is slower. Free-plan limits (storage, compute hours) can
  change. Data sits with a third party.

### Option B: Supabase, free plan
- Pros: 500 MB free, with pgvector.
- Cons: a free project pauses after a week without use and must be un-paused by hand. The
  direct connection needs IPv6 (otherwise use their pooler). It bundles auth, storage and
  APIs that we don't use.

### Option C: keep Docker Postgres on the PC
- Pros: offline, nothing to sign up for.
- Cons: the data stays on the PC, which is what the owner wants to stop.

## Decision

We will use **Neon** as the database for development and the app, set with `DATABASE_URL`.
The project runs Postgres 18 with pgvector 0.8.7 (our code needs pgvector 0.8 or newer). Use Neon's **direct** connection string (`neon connection-string`, the default), not the `-pooler` one: PgBouncer in transaction mode
breaks asyncpg's prepared statements. Settings accept the string exactly as Neon shows it
(`postgresql://…?sslmode=require&channel_binding=require`) and convert it for asyncpg
(`asyncpg_url()` in `backend/app/core/config.py`). TLS stays required.

Docker Compose Postgres stays in the repo as an optional offline setup; it is no longer the
default path in the docs. The old local data is not migrated (the owner chose to start fresh).

## Consequences

- Positive: no database on the PC, no Docker needed day to day. The same database is reachable
  from anywhere.
- Negative / risks:
  - Every query crosses the internet, so it's slower than localhost. Idle wake-up adds a delay
    to the first request.
  - Integration tests run against the same Neon database. They only create users on the
    `auth-test.example` domain and delete them afterwards.
  - Study notes are stored at a third party (as with Voyage AI, ADR-0008).
  - The connection string contains the database password. It belongs only in `.env`.
- Follow-ups: a separate Neon branch for tests (its own `DATABASE_URL`) if the test data ever
  gets in the way. Backups come from Neon's point-in-time restore window on the free plan.
