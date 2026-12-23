---
title: Glossary
status: active
last_updated: 2026-12-07
owner: team
---

# Glossary

| Term | Meaning |
|---|---|
| Document | One ingested source of study material (table `documents`) |
| Chunk | A piece of a document sized for retrieval, with its embedding (table `chunks`) |
| Embedding | Vector representation of text; similar meaning → nearby vectors |
| RAG | Retrieval-augmented generation: retrieve relevant chunks, then have the LLM answer from them |
| Top-k | Number of chunks retrieved per question |
| HNSW | Graph-based approximate nearest-neighbour index used by pgvector |
| Cosine distance | `1 - cosine similarity`; the vector distance we index on |
| Hybrid search | Combining vector search with keyword/full-text search |
| Reranking | Re-scoring retrieved chunks with a stronger model before generation |
| Effort | Claude API setting controlling reasoning depth vs. token spend |
| SSE | Server-Sent Events: one-way streaming HTTP used for answers |
| ADR | Architecture Decision Record (`docs/adr/`) |
