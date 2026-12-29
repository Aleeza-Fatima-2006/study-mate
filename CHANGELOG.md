# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- Subjects: `GET/POST /api/v1/subjects`, `GET/PATCH/DELETE /api/v1/subjects/{id}`, with
  semester and self-study kinds, private to each student (migration 0004). The home page now
  lists subjects by group (this semester, self-study, previous); a subject page allows rename
  and delete.
- Student profile: `GET/PATCH /api/v1/profile` (university, degree, semester 1–12, interests;
  migration 0003) and a `/profile` page linked from the header.
- Alembic autogenerate now ignores raw-SQL indexes (the HNSW index) instead of trying to drop
  them (`RAW_SQL_INDEXES` in `backend/alembic/env.py`).
- Feature spec `docs/features/subjects-and-semesters.md` (Phase 2).
- Login sessions: `POST /api/v1/auth/login` sets an httpOnly JWT cookie; `GET /api/v1/auth/me`,
  `POST /api/v1/auth/logout`; `CurrentUser` dependency (ADR-0006, new dependency `PyJWT`).
  New settings `AUTH_SECRET_KEY`, `AUTH_TOKEN_EXPIRE_MINUTES`, `AUTH_COOKIE_NAME`.
- Frontend `/login` and `/register` pages and a header showing the logged-in user with a
  "Log out" button.
- `POST /api/v1/auth/register`: creates a student account; passwords stored as Argon2id hashes
  (ADR-0005, new dependency `argon2-cffi`).
- `users` table (migration 0002) and `User` model: first step of authentication
  (`docs/features/authentication.md`).
- Monorepo scaffold: FastAPI backend, Next.js frontend, PostgreSQL 17 + pgvector via Docker Compose.
- Initial schema (`documents`, `chunks` with HNSW vector index), Alembic setup.
- Baseline RAG pipeline: chunking, embedder abstraction (fake provider), pgvector retrieval,
  Claude streaming answers over SSE with citations.
- Claude Code setup: CLAUDE.md files, path-scoped rules, hooks, skills, subagents.
- Documentation system: architecture docs, ADRs 0001-0004, API reference, guides, templates.

### Changed
- The home page shows subjects instead of the chat box. Chat moves to each subject's page
  (Phase 2 Step 4).
- Roadmap Phase 2 is now profile, subjects (semester and self-study), a chat per subject, the
  semester review and file upload. Conversations moved in from "Later".
- `/chat` routes now require login (`401` otherwise). The home page asks logged-out visitors to
  log in instead of showing the chat.
- Roadmap reorganised into phases: accounts (Phase 1) now come before courses and RAG quality.

### Fixed
- Docker Compose: DB host port 5433 now maps to container port 5432 (was 5433:5433, which
  reset connections); backend container connects to `db:5432`.
