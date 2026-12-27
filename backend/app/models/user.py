"""User accounts: one row per student who can log in.

The password is never stored. Only a one-way hash (made by the auth service, Step 2) goes into
`hashed_password`. Emails are stored lowercased by the service, so the unique constraint also
blocks "Ali@x.com" vs "ali@x.com" duplicates.
"""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"

    # 320 = longest valid email address (64 local part + @ + 255 domain).
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
