---
title: LLM integration (Claude)
status: active
last_updated: 2026-12-30
owner: team
---

# LLM integration (Claude)

## Gateway

`backend/app/services/llm/client.py` is the only module that calls the Claude API (official
`anthropic` Python SDK, `AsyncAnthropic`). Benefits: one place for model choice, streaming,
refusal handling, logging, and later caching and cost tracking.

## Current configuration

| Setting | Value | Env |
|---|---|---|
| Model | `claude-opus-5-5` | `ANTHROPIC_MODEL` |
| Thinking | adaptive (`thinking={"type":"adaptive"}`) | - |
| Effort | `medium` (Opus 5.5 default; raise for harder reasoning) | `ANTHROPIC_EFFORT` |
| Max output | 64000 tokens, streamed | `LLM_MAX_TOKENS` |
| Refusal fallback | server-side `fallbacks="default"` (beta `server-side-fallback-2026-07-01`) | - |
| Retries | SDK default (2) | - |

Credentials: resolved by the SDK (`ANTHROPIC_API_KEY` or an `ant auth login` profile). Never in
code or the frontend.

## Behaviour notes

- Responses are always streamed; the final message is inspected for `stop_reason`
  (`refusal`, `max_tokens`) and token usage is logged (`llm.completed`).
- Opus 5.5 rejects disabled thinking, `budget_tokens`, assistant prefill, and forced
  `tool_choice`. Use effort, structured outputs, and `tool_choice: auto` + `strict` instead.

## Prompts

Registry: `backend/app/services/llm/prompts.py`.

| Name | Purpose | Notes |
|---|---|---|
| `RAG_SYSTEM_V1` | Answer from retrieved sources with `[n]` citations | Static (cacheable). No longer used; kept for comparison, can be removed |
| `RAG_SYSTEM_V2` | Same, plus: earlier chat turns are context for follow-ups; `<context>` sources belong to the latest question only; old citation numbers may not match | Static (cacheable). In use since Phase 2 Step 4 |

Versioning: `<NAME>_V<N>`; bump on behaviour change, keep the old one until unused, note changes
here.

## Conversation history (memory)

Each subject has one saved chat (`chat_messages`). For a new question, `routes/chat.py` loads
the last `CHAT_HISTORY_MESSAGES` messages (default 10) and `pipeline.build_messages` sends them
as earlier turns, then the new question with its retrieved `<context>`.

- Earlier questions are sent as typed, without their old context. Only the newest turn
  carries sources, so the prompt stays small and the sources match what was just asked.
- Retrieval uses only the new question. Follow-ups like "explain that simpler" may retrieve
  weaker sources, and the model relies on the history for those.
- `build_messages` repairs saved chats so they fit the API: it drops a leading answer and
  joins two same-role messages in a row (left by a failed answer).
- Cost: every remembered message is resent as input tokens on each question. Lower
  `CHAT_HISTORY_MESSAGES` to cut cost (0 = no memory).
- Saving: the question is saved before streaming. The answer is saved only once it has
  finished, through its own session (`SessionFactory` dependency), so a failed or cancelled
  answer leaves just the question.

## Planned

- Prompt caching (`cache_control`) once system prompt + tools exceed the minimum cacheable size.
- Structured outputs for quizzes / flashcards.
- Evals before tuning prompts or effort.
- Cost tracking per request from `usage`.
