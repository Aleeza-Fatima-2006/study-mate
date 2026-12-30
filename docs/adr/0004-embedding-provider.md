# ADR-0004: Embedding provider

- **Status:** Superseded by ADR-0008
- **Date:** 2026-12-07

## Context

Claude does not offer an embeddings endpoint, so the RAG pipeline needs a separate embedding
model. The code depends only on the `Embedder` protocol
(`backend/app/services/rag/embeddings.py`); a `FakeEmbedder` is used until this is decided.
The schema currently assumes 1024 dimensions.

## Options considered

- **Hosted embedding API** (e.g. Voyage AI, which Anthropic's docs recommend; or others):
  strong quality, no infra; per-token cost, data leaves our infra.
- **Self-hosted open model** (e.g. sentence-transformers / BGE / E5 family): no per-call cost,
  data stays local; needs CPU/GPU capacity and model ops.

## Decision

Pending: to be decided in the RAG design discussion. Criteria: retrieval quality on our study
material (measure with a small eval set), cost, latency, privacy, dimension.

## Consequences

- Until decided, retrieval results are not semantically meaningful.
- Choosing a model with a dimension other than 1024 requires a migration.
