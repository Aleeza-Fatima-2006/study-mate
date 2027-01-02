---
title: Architecture Decision Records
status: active
last_updated: 2027-01-02
owner: team
---

# Architecture Decision Records

Format: [Michael Nygard's ADR](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions).
New ADR: `/adr <title>` or copy [0000-template.md](0000-template.md).

| # | Title | Status |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-tech-stack.md) | Core tech stack and monorepo | Accepted |
| [0003](0003-pgvector-for-vector-search.md) | pgvector for vector search | Accepted |
| [0004](0004-embedding-provider.md) | Embedding provider | Superseded by [ADR-0008](0008-voyage-embeddings.md) |
| [0005](0005-password-hashing.md) | Password hashing with Argon2id (argon2-cffi) | Accepted |
| [0006](0006-session-tokens.md) | Login sessions as a JWT in an httpOnly cookie | Accepted |
| [0007](0007-file-parsing.md) | Parse uploads with pypdf and python-docx; keep only the text | Accepted |
| [0008](0008-voyage-embeddings.md) | Embeddings from Voyage AI (`voyage-4`, 1024 dimensions) | Accepted |
| [0009](0009-hosted-postgres-neon.md) | Host the database on Neon (free plan) | Superseded by [ADR-0010](0010-local-postgres-neon-for-deployment.md) |
| [0010](0010-local-postgres-neon-for-deployment.md) | Local Postgres for development, Neon when we deploy | Accepted |
