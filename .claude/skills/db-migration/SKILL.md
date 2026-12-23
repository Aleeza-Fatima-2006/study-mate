---
name: db-migration
description: Create and review an Alembic migration for a schema change (tables, columns, indexes, pgvector). Use whenever SQLAlchemy models change.
argument-hint: "<short description of the change>"
---

# Database migration workflow

1. Change/add the SQLAlchemy model in `backend/app/models/`; register new models in `app/models/__init__.py`.
2. Make sure Postgres is up (`docker compose ps`; if not, ask the user to run `make db-up`).
3. Generate: `cd backend && uv run alembic revision --autogenerate -m "<description>"`.
4. **Review the generated file by hand.** Autogenerate misses or mangles:
   - pgvector indexes (add `op.execute("CREATE INDEX ... USING hnsw (... vector_cosine_ops)")`)
   - server defaults, enum type creation/drop, renames (shown as drop + add: fix to `alter_column`)
   - data migrations / backfills
5. Ensure `downgrade()` reverses `upgrade()`.
6. Ask the user before applying: `uv run alembic upgrade head`. Then verify with `uv run alembic current`.
7. Test the round trip when practical: `downgrade -1` then `upgrade head`.
8. Update `docs/architecture/database.md` (tables, columns, indexes).
