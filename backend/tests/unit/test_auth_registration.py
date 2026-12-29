"""Password hashing, email normalisation and register_user (with a fake session, no DB)."""

from typing import Any, cast

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.services.auth.passwords import hash_password, needs_rehash, verify_password
from app.services.auth.registration import (
    EmailAlreadyRegisteredError,
    normalize_email,
    register_user,
)


def test_hash_is_not_the_password_and_is_salted() -> None:
    first, second = hash_password("correct horse"), hash_password("correct horse")
    assert "correct horse" not in first
    assert first.startswith("$argon2id$")
    assert first != second  # fresh random salt each time


def test_verify_accepts_right_and_rejects_wrong_password() -> None:
    hashed = hash_password("correct horse")
    assert verify_password(hashed, "correct horse")
    assert not verify_password(hashed, "wrong horse")
    assert not verify_password("not-a-hash", "correct horse")


def test_fresh_hash_does_not_need_rehash() -> None:
    assert not needs_rehash(hash_password("correct horse"))


def test_normalize_email() -> None:
    assert normalize_email("  Ali@Example.COM ") == "ali@example.com"


class FakeSession:
    """Just enough of AsyncSession for register_user."""

    def __init__(self, *, duplicate: bool = False) -> None:
        self.duplicate = duplicate
        self.added: list[User] = []
        self.rolled_back = False

    def add(self, obj: User) -> None:
        self.added.append(obj)

    async def commit(self) -> None:
        if self.duplicate:
            raise IntegrityError("INSERT", {}, Exception("uq_users_email"))

    async def rollback(self) -> None:
        self.rolled_back = True

    async def refresh(self, obj: Any) -> None:
        pass


async def test_register_user_stores_hash_and_lowercased_email() -> None:
    session = FakeSession()
    user = await register_user(
        cast(AsyncSession, session),
        email="Ali@Example.com",
        password="correct horse",
        full_name="Ali Khan",
    )
    assert session.added == [user]
    assert user.email == "ali@example.com"
    assert user.full_name == "Ali Khan"
    assert user.hashed_password != "correct horse"
    assert verify_password(user.hashed_password, "correct horse")


async def test_register_user_duplicate_email_raises_and_rolls_back() -> None:
    session = FakeSession(duplicate=True)
    with pytest.raises(EmailAlreadyRegisteredError):
        await register_user(
            cast(AsyncSession, session),
            email="ali@example.com",
            password="correct horse",
            full_name="Ali Khan",
        )
    assert session.rolled_back
