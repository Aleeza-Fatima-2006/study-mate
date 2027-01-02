# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- pgAdmin for browsing the local database: `make pgadmin` → http://localhost:5050, opt-in
  `tools` profile in `docker-compose.yml`, pre-registered server (`infra/pgadmin/servers.json`).
- ADR-0010 (supersedes ADR-0009): local Docker Postgres for development, Neon (free hosted
  Postgres + pgvector) when we deploy. The Neon trial project, CLI link and tooling were removed.
  `DATABASE_URL` can still be pasted exactly as Neon shows it; `sslmode`/`channel_binding` are
  converted for asyncpg.
- ADR-0008: embeddings will come from Voyage AI (`voyage-4`, 1024 dimensions), superseding
  ADR-0004. Phase 3 plan in `docs/roadmap.md`.
- File upload: `POST /api/v1/subjects/{id}/documents/upload` turns a PDF, Word (.docx),
  Markdown or .txt file into a note. Only the extracted text is stored (ADR-0007, new
  dependencies `pypdf` and `python-docx`). Files are checked by signature, not just extension;
  new setting `UPLOAD_MAX_BYTES` (default 10 MB, `413` above it). The notes panel has an
  "Upload file" button.
- Semester review: `GET/POST /api/v1/semester/review`. After a semester change, the student
  chooses keep / delete chat / delete everything for each old university subject and adds the
  new semester's subjects, all in one request. Self-study subjects are never included. New
  `/semester` page; the home page shows a banner until the review is done; saving a new
  semester on the profile opens the review.
- Saved chat per subject with memory: `GET/DELETE /api/v1/subjects/{id}/chat` (migration 0006,
  `chat_messages`). The last `CHAT_HISTORY_MESSAGES` (new setting, default 10) messages are sent
  to Claude, so follow-ups work. New prompt `RAG_SYSTEM_V2`. The subject page shows the
  conversation and a "Delete chat" button.
- Private notes: `POST/GET /api/v1/subjects/{id}/documents`, `DELETE /api/v1/documents/{id}`
  (migration 0005: documents get `user_id` + `subject_id`). A subject's page has a notes
  panel and its own chat.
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
- `HTTP_422_UNPROCESSABLE_ENTITY` replaced by `HTTP_422_UNPROCESSABLE_CONTENT` (Starlette
  deprecation).
- **Breaking:** chat is now per subject (`POST /api/v1/subjects/{id}/chat/stream`) and searches
  only that subject's notes. The open `GET/POST /api/v1/documents` and `POST /api/v1/chat/stream`
  are removed. Migration 0005 deletes old documents that have no owner.
- The home page shows subjects instead of the chat box. Chat moves to each subject's page
  (Phase 2 Step 4).
- Roadmap Phase 2 is now profile, subjects (semester and self-study), a chat per subject, the
  semester review and file upload. Conversations moved in from "Later".
- `/chat` routes now require login (`401` otherwise). The home page asks logged-out visitors to
  log in instead of showing the chat.
- Roadmap reorganised into phases: accounts (Phase 1) now come before courses and RAG quality.

### Fixed
- Backend container crashed on start: with no `.dockerignore`, `COPY . .` replaced the image's
  virtualenv with the host's `.venv`. Added `.dockerignore` files (backend and frontend) and the
  backend image now runs `alembic`/`fastapi` from its own `.venv`.
- An empty `AUTH_SECRET_KEY=` line in `.env` no longer breaks logins; it is treated as unset
  (random key in local/test).
- Chat stream: a failure that isn't an Anthropic API error (e.g. missing API credentials) now
  ends with an `error` event instead of cutting the stream silently.
- Docker Compose: DB host port 5433 now maps to container port 5432 (was 5433:5433, which
  reset connections); backend container connects to `db:5432`.
