---
title: Roadmap
status: active
last_updated: 2026-12-07
owner: team
---

# Roadmap

## Now: foundation (done)

- Monorepo, Docker Postgres + pgvector, FastAPI + Next.js skeletons
- Baseline RAG: chunking, embedder interface, pgvector retrieval, Claude streaming with citations
- Docs system and Claude Code setup

## Next: RAG design (to discuss)

- [ ] Choose embedding provider (ADR-0004) and dimension
- [ ] File upload + parsing (PDF, DOCX, Markdown)
- [ ] Chunking strategy (structure/token aware)
- [ ] Hybrid retrieval (dense + full-text), reranking
- [ ] Evaluation set and metrics

## Later

- [ ] Auth and per-user document scoping
- [ ] Conversations (multi-turn history)
- [ ] Study features: quizzes, flashcards, summaries (structured outputs)
- [ ] Prompt caching and cost tracking
- [ ] CI (lint, tests, build), deployment
