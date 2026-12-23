---
title: LLM integration (Claude)
status: active
last_updated: 2026-12-07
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
| `RAG_SYSTEM_V1` | Answer from retrieved sources with `[n]` citations | Static (cacheable) |

Versioning: `<NAME>_V<N>`; bump on behaviour change, keep the old one until unused, note changes
here.

## Planned

- Prompt caching (`cache_control`) once system prompt + tools exceed the minimum cacheable size.
- Conversation history / multi-turn.
- Structured outputs for quizzes / flashcards.
- Evals before tuning prompts or effort.
- Cost tracking per request from `usage`.
