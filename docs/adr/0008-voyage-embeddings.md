# ADR-0008: Embeddings from Voyage AI (`voyage-4`, 1024 dimensions)

- **Status:** Accepted
- **Date:** 2026-12-30
- **Deciders:** project owner
- **Supersedes:** [ADR-0004](0004-embedding-provider.md)

## Context

Retrieval needs embeddings: vectors that describe what a text means, so a question finds the
notes about the same thing even when the words differ. Claude has no embeddings endpoint, so
a second provider is needed. Until now the app used `FakeEmbedder` (hash-based vectors, no
meaning), so retrieval was effectively random ([architecture/rag.md](../architecture/rag.md)).

Forces:

- **Cost:** a student project. A free allowance that covers development and normal use.
- **Quality:** retrieval quality decides answer quality.
- **Fit:** the `chunks.embedding` column is `vector(1024)` (migration 0001). Our `Embedder`
  protocol already separates `query` and `document` inputs.
- **Effort:** no model hosting, GPUs or large downloads on a laptop.
- **Privacy:** note text leaves our infrastructure if we use a hosted API.

## Options considered

### Option A: Voyage AI, hosted API
- Pros: Anthropic's documentation recommends it for use with Claude. Strong retrieval quality.
  The first 200 million tokens are free per account on `voyage-4`, `voyage-4-lite` and
  `voyage-4-large`. After that it costs $0.06 per million tokens for `voyage-4` ($0.02 for
  `-lite`, $0.12 for `-large`). The default output is 1024 dimensions, which matches our
  column, so no migration is needed. `input_type` takes `query` / `document`, like our
  protocol. 32k-token context. There is an official Python SDK (`voyageai`) with an async
  client.
- Cons: note text is sent to a third party. It needs an API key and network access. Usage
  past the free tokens is billed.

### Option B: self-hosted open model (e.g. BGE / E5 via sentence-transformers)
- Pros: free forever. Text never leaves the machine.
- Cons: a 1–2 GB download plus PyTorch. Slow on a laptop CPU. Usually lower quality than
  Option A. The model has to be operated (memory, start-up time, upgrades).

### Option C: Google Gemini embeddings, free tier
- Pros: free, with rate limits.
- Cons: Google has been tightening the free-tier quotas. Free-tier content may be used to
  improve Google's products. We would have to set the output dimension to fit 1024.

## Decision

We will use **Voyage AI** with model **`voyage-4`**, requesting `output_dimension=1024` and
`input_type="document"` / `"query"`. It gives the best quality for the least effort, fits the
existing schema and protocol unchanged, and its free tokens cover this project. `voyage-4-lite`
(cheaper) and `voyage-4-large` (better) can be chosen with the `VOYAGE_MODEL` setting, but the
vectors of different models must not be mixed (re-embed after switching).

`FakeEmbedder` stays the default for local runs without a key and in tests. Tests never call
Voyage.

## Consequences

- Positive: retrieval becomes meaningful, the main goal of Phase 3. No schema change.
- Negative / risks:
  - Students' note text is sent to Voyage AI. Mention this in user-facing docs before real
    users join.
  - New dependency `voyageai`, plus a network call on every note save and every question.
    Voyage outages surface as "search unavailable" errors.
  - Switching model or dimension later means re-embedding every chunk (and a migration if the
    dimension changes).
- Follow-ups (Phase 3, steps 3–5):
  - Settings `EMBEDDING_PROVIDER=voyage`, `VOYAGE_API_KEY` (secret), `VOYAGE_MODEL`.
  - `VoyageEmbedder` in `backend/app/services/rag/embeddings.py`, the only module importing
    `voyageai`.
  - A re-embed command for chunks that still have fake vectors. Record the model in chunk
    metadata.
