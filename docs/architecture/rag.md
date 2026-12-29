---
title: RAG pipeline
status: draft
last_updated: 2026-12-29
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
| Storage | `models/document.py` | pgvector `vector(1024)`, HNSW cosine; every document has `user_id` + `subject_id` | Metadata filters |
| Retrieval | `services/rag/retriever.py` | Dense top-k (k=6) **within one subject of one student** | Hybrid (dense + Postgres full-text), reranking, MMR |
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

## Scoping (privacy)

`search_chunks` always filters on `Document.subject_id` **and** `Document.user_id`. The
caller (`routes/chat.py`) has already checked the subject belongs to the logged-in student, and
the `user_id` filter is a second guard. A test checks that one student's search never returns
another's chunks (`tests/integration/test_documents.py`).

Filtered HNSW search: a plain HNSW scan finds the nearest chunks across *all* students and
filters afterwards, which can return fewer than top-k (or zero) rows for one subject. We
set `SET LOCAL hnsw.iterative_scan = relaxed_order` (pgvector ≥ 0.8) so the scan continues
until enough rows pass the filter. Rows may come back slightly out of order, so we sort them
again in Python.

## Security

Retrieved text is untrusted (users upload it). It is placed in the user turn inside
`<context><source>` tags, never in the system prompt, to limit prompt-injection impact.
