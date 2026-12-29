"""link documents to users and subjects (documents become private)

DATA LOSS ON UPGRADE: documents created before this migration have no owner and can't be given
one, so they are deleted, together with their chunks (ON DELETE CASCADE). They only exist in
development databases: there are no real users' notes from before Phase 2. Downgrade removes
the owner columns but can't bring those documents back.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("DELETE FROM documents")  # ownerless pre-Phase-2 dev data, see docstring

    op.add_column("documents", sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False))
    op.add_column(
        "documents", sa.Column("subject_id", postgresql.UUID(as_uuid=True), nullable=False)
    )
    op.create_foreign_key(
        op.f("fk_documents_user_id_users"),
        "documents",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        op.f("fk_documents_subject_id_subjects"),
        "documents",
        "subjects",
        ["subject_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index(op.f("ix_documents_user_id"), "documents", ["user_id"])
    op.create_index(op.f("ix_documents_subject_id"), "documents", ["subject_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_documents_subject_id"), table_name="documents")
    op.drop_index(op.f("ix_documents_user_id"), table_name="documents")
    op.drop_constraint(op.f("fk_documents_subject_id_subjects"), "documents", type_="foreignkey")
    op.drop_constraint(op.f("fk_documents_user_id_users"), "documents", type_="foreignkey")
    op.drop_column("documents", "subject_id")
    op.drop_column("documents", "user_id")
