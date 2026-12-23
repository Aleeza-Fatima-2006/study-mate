---
title: RAG pipeline
status: draft
last_updated: 2026-12-07
owner: team
---

# RAG pipeline

Baseline implementation exists; design details will be decided in upcoming discussions. This doc
records what exists now and the extension points.

## Pipeline

```mermaid
flowchart LR
  subgraph Ingest
    T[Raw text] --> CH[chunk_text] --> EM[Embedder.embed document] --> ST[(documents + chunks)]
  end
  subgraph Query
    Q[Question] --> QE[Embedder.embed query] --> R[search_chunks top-k cosine] --> P[build_rag_user_message] --> L[Claude stream_text] --> A[SSE answer + sources]
  end
  ST -.-> R
```

| Stage | Code | Current baseline | Likely next step |
|---|---|---|---|
| Parsing | - | Plain text only (`POST /documents`) | PDF/DOCX/Markdown parsing, file upload |
| Chunking | `services/rag/chunking.py` | Recursive char splitter, 1000 chars, 150 overlap | Token-aware, heading/structure-aware chunks |
| Embedding | `services/rag/embeddings.py` | `FakeEmbedder` (hash, no semantics) | Real provider (ADR-0004) |
| Storage | `models/document.py` | pgvector `vector(1024)`, HNSW cosine | Per-user scoping, metadata filters |
| Retrieval | `services/rag/retriever.py` | Dense top-k (k=6) | Hybrid (dense + Postgres full-text), reranking, MMR |
| Generation | `services/rag/pipeline.py`, `llm/` | Claude, cited sources `[n]` | Conversation history, citations API |
| Evaluation | - | none | Golden Q&A set, retrieval recall@k, answer faithfulness |

## Important: the fake embedder

With `EMBEDDING_PROVIDER=fake` retrieval is effectively random. The plumbing works end-to-end,
but answers are not grounded until a real provider is configured.

## Extension points

- New embedder: implement the `Embedder` protocol, add to `get_embedder()` and the
  `embedding_provider` Literal in settings.
- Retrieval strategies: keep `search_chunks` signature; add new functions and choose in `pipeline`.
- Prompt changes: new `RAG_SYSTEM_V<N>` in `llm/prompts.py`.

## Security

Retrieved text is untrusted (users upload it). It is placed in the user turn inside
`<context><source>` tags, never in the system prompt, to limit prompt-injection impact.
