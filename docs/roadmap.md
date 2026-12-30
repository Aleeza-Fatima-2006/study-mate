---
title: Roadmap
status: active
last_updated: 2026-12-29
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

## Phase 2: profile, subjects and private material (in progress)

Spec: [features/subjects-and-semesters.md](features/subjects-and-semesters.md)

- [x] Student profile (university, degree, semester, interests)
- [x] Subjects (semester and self-study)
- [x] Documents belong to a user and a subject; retrieval scoped to the subject
- [x] One saved chat per subject, remembering recent messages
- [x] Semester change review (keep / delete chat / delete everything)
- [ ] File upload + parsing (PDF, DOCX, Markdown), text only

## Phase 3: RAG quality

- [ ] Choose embedding provider (ADR-0004) and dimension
- [ ] Chunking strategy (structure/token aware)
- [ ] Hybrid retrieval (dense + full-text), reranking
- [ ] Evaluation set and metrics

## Later

- [ ] Study features: quizzes, flashcards, summaries (structured outputs)
- [ ] Prompt caching and cost tracking
- [ ] CI (lint, tests, build), deployment
