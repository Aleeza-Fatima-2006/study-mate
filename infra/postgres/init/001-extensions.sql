-- Runs once, on first container start with an empty volume.
-- Alembic also creates the extension; this is a convenience for fresh databases.
CREATE EXTENSION IF NOT EXISTS vector;
