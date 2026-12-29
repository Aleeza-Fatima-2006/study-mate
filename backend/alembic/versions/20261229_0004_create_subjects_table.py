"""create subjects table: a student's semester and self-study subjects

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "subjects",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("semester", sa.SmallInteger(), nullable=True),
        sa.Column("archived", sa.Boolean(), server_default="false", nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_subjects")),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_subjects_user_id_users"), ondelete="CASCADE"
        ),
        sa.CheckConstraint(
            "kind IN ('semester', 'self_study')", name=op.f("ck_subjects_kind_valid")
        ),
        sa.CheckConstraint(
            "(kind = 'semester' AND semester IS NOT NULL)"
            " OR (kind = 'self_study' AND semester IS NULL)",
            name=op.f("ck_subjects_semester_matches_kind"),
        ),
        sa.CheckConstraint("semester BETWEEN 1 AND 12", name=op.f("ck_subjects_semester_range")),
    )
    op.create_index(op.f("ix_subjects_user_id"), "subjects", ["user_id"])
    # One name per group, ignoring case. coalesce() because NULLs never clash in a unique index.
    op.create_index(
        "uq_subjects_user_group_name",
        "subjects",
        [
            "user_id",
            "kind",
            sa.literal_column("coalesce(semester, 0)"),
            sa.literal_column("lower(name)"),
        ],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_subjects_user_group_name", table_name="subjects")
    op.drop_index(op.f("ix_subjects_user_id"), table_name="subjects")
    op.drop_table("subjects")
