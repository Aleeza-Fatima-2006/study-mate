"""User accounts: one row per student who can log in, plus their academic profile.

The password is never stored. Only a one-way hash (made by `services/auth/passwords.py`) goes
into `hashed_password`. Emails are stored lowercased by the service, so the unique constraint
also blocks "Ali@x.com" vs "ali@x.com" duplicates.
"""

from sqlalchemy import CheckConstraint, SmallInteger, String, text
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

MIN_SEMESTER, MAX_SEMESTER = 1, 12


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            f"semester BETWEEN {MIN_SEMESTER} AND {MAX_SEMESTER}", name="semester_range"
        ),
    )

    # 320 = longest valid email address (64 local part + @ + 255 domain).
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)

    # --- Academic profile (all optional; edited on the Profile page) ---
    university: Mapped[str | None] = mapped_column(String(200))
    degree: Mapped[str | None] = mapped_column(String(200))
    # Current semester. Changing it triggers the semester review (see the subjects spec).
    semester: Mapped[int | None] = mapped_column(SmallInteger)
    interests: Mapped[list[str]] = mapped_column(
        ARRAY(String(50)), default=list, server_default=text("'{}'"), nullable=False
    )
