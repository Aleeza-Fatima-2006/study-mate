"""Subjects a student studies: university subjects for one semester, or self-study subjects.

Each subject owns its notes (documents) and its one chat (features/subjects-and-semesters.md).
"""

import uuid
from typing import Literal

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Index, SmallInteger, String, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

SubjectKind = Literal["semester", "self_study"]
SUBJECT_KINDS: tuple[SubjectKind, ...] = ("semester", "self_study")


class Subject(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "subjects"
    __table_args__ = (
        CheckConstraint("kind IN ('semester', 'self_study')", name="kind_valid"),
        # A university subject belongs to exactly one semester; a self-study subject to none.
        CheckConstraint(
            "(kind = 'semester' AND semester IS NOT NULL)"
            " OR (kind = 'self_study' AND semester IS NULL)",
            name="semester_matches_kind",
        ),
        CheckConstraint("semester BETWEEN 1 AND 12", name="semester_range"),
        # No two subjects with the same name (ignoring case) in the same group, e.g. two
        # "Databases" in semester 3. coalesce() because NULLs never clash in a unique index.
        Index(
            "uq_subjects_user_group_name",
            "user_id",
            "kind",
            text("coalesce(semester, 0)"),
            text("lower(name)"),
            unique=True,
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    semester: Mapped[int | None] = mapped_column(SmallInteger)
    # True once the student chose "keep" for it in a semester review (or "delete chat").
    archived: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default="false", nullable=False
    )
