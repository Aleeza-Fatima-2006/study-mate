---
title: Roadmap
status: active
last_updated: 2026-12-30
owner: team
---

# Roadmap

Every Study-Mate feature belongs to one student, so accounts come first. RAG design work
continues alongside, but per-user features build on Phase 1.

## Phase 0: foundation (done)

- Monorepo, Docker Postgres + pgvector, FastAPI + Next.js skeletons
- Baseline RAG: chunking, embedder interface, pgvector retrieval, Claude streaming with citations
- Docs system and Claude Code setup

## Phase 1: accounts (done)

Spec: [features/authentication.md](features/authentication.md)

- [x] `users` table (migration 0002)
- [x] Register: `POST /api/v1/auth/register` with password hashing
- [x] Login (JWT cookie), `GET /api/v1/auth/me`, logout
- [x] Protect `/chat` with `CurrentUser` (`/documents` waits for per-user documents in Phase 2)
- [x] Frontend register / login / logout pages

## Phase 2: profile, subjects and private material (done)

Spec: [features/subjects-and-semesters.md](features/subjects-and-semesters.md)

- [x] Student profile (university, degree, semester, interests)
- [x] Subjects (semester and self-study)
- [x] Documents belong to a user and a subject; retrieval scoped to the subject
- [x] One saved chat per subject, remembering recent messages
- [x] Semester change review (keep / delete chat / delete everything)
- [x] File upload + parsing (PDF, DOCX, Markdown), text only

## Phase 3: RAG quality

Small steps, each started only when asked:

- [x] 1. Choose embedding provider and dimension: Voyage AI `voyage-4`, 1024 (ADR-0008)
- [ ] 2. Voyage account (done) + API key in `.env` (the user does this)
- [ ] 3. Settings: `EMBEDDING_PROVIDER=voyage`, `VOYAGE_API_KEY`, `VOYAGE_MODEL`
- [ ] 4. `VoyageEmbedder` (real embeddings)
- [ ] 5. Re-embed notes saved with fake vectors
- [ ] 6. Evaluation set and recall@k baseline
- [ ] 7. Chunking strategy (heading-aware)
- [ ] 8. Hybrid retrieval (dense + Postgres full-text)
- [ ] 9. Reranking (only if the eval shows it helps)
- [ ] 10. Docs wrap-up

## Later

- [ ] Study features: quizzes, flashcards, summaries (structured outputs)
- [ ] Prompt caching and cost tracking
- [ ] CI (lint, tests, build), deployment
