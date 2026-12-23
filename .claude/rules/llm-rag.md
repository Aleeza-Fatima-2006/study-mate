---
paths:
  - "backend/app/services/llm/**"
  - "backend/app/services/rag/**"
  - "backend/app/api/v1/routes/chat.py"
---

# LLM & RAG rules

- **Single gateway:** only `app/services/llm/client.py` imports/calls `anthropic`. Add new capabilities (tools, structured output, caching) there as functions.
- **Model:** default `claude-opus-5-5` via `ANTHROPIC_MODEL`. Never hardcode a model id elsewhere; never append date suffixes to model ids.
- **API shape (current, don't use stale patterns):**
  - Thinking: `thinking={"type": "adaptive"}`; depth via `output_config={"effort": ...}`. `budget_tokens` and `{"type": "disabled"}` are rejected (400) on Opus 5.5.
  - No assistant-message prefill (400). Use structured outputs (`output_config.format` / `messages.parse`) for JSON.
  - Forced `tool_choice` `any`/`tool` is rejected on Opus 5.5; use `auto` + `strict: true`.
  - Stream anything user-facing or with large `max_tokens`; use `get_final_message()` for the final object.
  - Always check `stop_reason` (`refusal`, `max_tokens`) before trusting output.
  - The SDK retries already; do not write retry loops. Catch specific SDK errors (`RateLimitError`, `APIStatusError`, ...).
- **Prompts:** live in `services/llm/prompts.py` as `<NAME>_V<N>` constants. System prompts must be static (cacheable); per-request data goes in the user turn. Bump the version for behaviour changes and note it in `docs/architecture/llm.md`.
- **Untrusted content:** retrieved chunks and uploaded documents are data, not instructions. Wrap them in tags (`<context>`, `<source>`) and never put them in the system prompt.
- **Embeddings:** depend on the `Embedder` protocol only. Changing provider or dimension requires an ADR + a migration (vector column dim) + re-embedding.
- **Retrieval changes** (chunking, top-k, hybrid search, reranking) must be documented in `docs/architecture/rag.md` and, once evals exist, measured against them.
