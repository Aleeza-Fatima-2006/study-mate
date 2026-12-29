"""add profile columns to users: university, degree, semester, interests

All new columns are optional (nullable, or an empty-array default), so existing accounts stay
valid with no backfill.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("users", sa.Column("university", sa.String(200), nullable=True))
    op.add_column("users", sa.Column("degree", sa.String(200), nullable=True))
    op.add_column("users", sa.Column("semester", sa.SmallInteger(), nullable=True))
    op.add_column(
        "users",
        sa.Column(
            "interests",
            postgresql.ARRAY(sa.String(50)),
            server_default=sa.text("'{}'"),
            nullable=False,
        ),
    )
    op.create_check_constraint(op.f("ck_users_semester_range"), "users", "semester BETWEEN 1 AND 12")


def downgrade() -> None:
    op.drop_constraint(op.f("ck_users_semester_range"), "users", type_="check")
    op.drop_column("users", "interests")
    op.drop_column("users", "semester")
    op.drop_column("users", "degree")
    op.drop_column("users", "university")
