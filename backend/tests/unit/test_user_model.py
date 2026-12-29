"""Checks the users table definition without needing a database."""

from sqlalchemy import UniqueConstraint

from app.models import Base, User


def test_users_table_is_registered() -> None:
    assert "users" in Base.metadata.tables
    assert User.__table__ is Base.metadata.tables["users"]


def test_users_columns_are_required() -> None:
    cols = User.__table__.c
    for name in ("id", "email", "hashed_password", "full_name", "created_at", "updated_at"):
        assert name in cols
    for name in ("email", "hashed_password", "full_name"):
        assert cols[name].nullable is False


def test_email_is_unique() -> None:
    uniques = {
        tuple(c.name for c in con.columns)
        for con in Base.metadata.tables["users"].constraints
        if isinstance(con, UniqueConstraint)
    }
    assert ("email",) in uniques


def test_no_plain_password_column() -> None:
    assert "password" not in User.__table__.c
