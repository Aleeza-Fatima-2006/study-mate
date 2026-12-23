---
paths:
  - "backend/app/models/**"
  - "backend/alembic/**"
  - "infra/postgres/**"
---

# Database rules (PostgreSQL + pgvector)

- **Every schema change = an Alembic migration.** Generate with `make revision m="..."`, then review and hand-edit the generated file. Never use `Base.metadata.create_all` outside tests.
- **Committed migrations are immutable** (a hook enforces this). Fix mistakes with a new migration.
- Every migration has a working `downgrade()` unless the change is truly irreversible; then say so in the docstring.
- Import new models in `app/models/__init__.py` or autogenerate will not see them.
- Use the shared mixins (`UUIDPrimaryKeyMixin`, `TimestampMixin`) and the naming convention in `models/base.py`.
- **pgvector:** vector columns use a fixed dimension; HNSW + `vector_cosine_ops` is the default index. Autogenerate does not create vector indexes; add them with `op.execute(...)`.
- Large-table changes (adding NOT NULL columns, building indexes) must be safe on live data: add nullable → backfill → constrain; `CREATE INDEX CONCURRENTLY` in a non-transactional migration.
- After any schema change, update `docs/architecture/database.md` (tables, indexes, ERD).
