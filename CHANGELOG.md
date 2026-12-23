# Changelog

All notable changes to this project are documented here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) · Versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added
- Monorepo scaffold: FastAPI backend, Next.js frontend, PostgreSQL 17 + pgvector via Docker Compose.
- Initial schema (`documents`, `chunks` with HNSW vector index), Alembic setup.
- Baseline RAG pipeline: chunking, embedder abstraction (fake provider), pgvector retrieval,
  Claude streaming answers over SSE with citations.
- Claude Code setup: CLAUDE.md files, path-scoped rules, hooks, skills, subagents.
- Documentation system: architecture docs, ADRs 0001-0004, API reference, guides, templates.

### Fixed
- Docker Compose: DB host port 5433 now maps to container port 5432 (was 5433:5433, which
  reset connections); backend container connects to `db:5432`.
