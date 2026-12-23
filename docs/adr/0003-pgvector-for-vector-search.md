# ADR-0003: pgvector for vector search

- **Status:** Accepted
- **Date:** 2026-12-07

## Context

RAG needs similarity search over chunk embeddings, alongside relational data (documents, users,
conversations).

## Options considered

- **pgvector in PostgreSQL:** one database, transactional consistency, SQL joins/filters with
  vectors, HNSW index. Scales well into millions of vectors.
- **Dedicated vector DB (Qdrant, Pinecone, Weaviate):** more ANN features and scale, but another
  system to run, sync and secure.

## Decision

Use **pgvector** with HNSW + cosine distance. Revisit if corpus size or latency demands exceed
what Postgres handles comfortably.

## Consequences

- Simple ops (one DB, one backup), joins and metadata filters in plain SQL.
- Hybrid search possible with Postgres full-text search in the same query.
- Vector dimension is fixed per column; model changes require migration + re-embedding.
