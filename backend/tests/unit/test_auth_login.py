"""Tokens and authenticate() without a database."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import jwt
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.services.auth.login import InvalidCredentialsError, authenticate
from app.services.auth.passwords import hash_password
from app.services.auth.tokens import (
    InvalidTokenError,
    create_access_token,
    decode_access_token,
)


def test_token_round_trip_gives_back_the_user_id() -> None:
    user_id = uuid.uuid4()
    assert decode_access_token(create_access_token(user_id)) == user_id


def test_token_holds_only_id_and_times() -> None:
    token = create_access_token(uuid.uuid4())
    claims = jwt.decode(token, options={"verify_signature": False})
    assert set(claims) == {"sub", "iat", "exp"}


def test_expired_token_is_rejected() -> None:
    long_ago = datetime.now(UTC) - timedelta(days=365)
    with pytest.raises(InvalidTokenError):
        decode_access_token(create_access_token(uuid.uuid4(), now=long_ago))


@pytest.mark.parametrize(
    "token",
    [
        "not-a-jwt",
        jwt.encode(
            {"sub": str(uuid.uuid4()), "exp": 9999999999}, "wrong-secret-key-32-bytes-long!!"
        ),
        jwt.encode({"sub": "not-a-uuid", "exp": 9999999999}, "x" * 32),
    ],
)
def test_bad_tokens_are_rejected(token: str) -> None:
    with pytest.raises(InvalidTokenError):
        decode_access_token(token)


def test_tampered_token_is_rejected() -> None:
    header, _payload, signature = create_access_token(uuid.uuid4()).split(".")
    forged = jwt.encode({"sub": str(uuid.uuid4()), "exp": 9999999999}, "x" * 32).split(".")[1]
    with pytest.raises(InvalidTokenError):
        decode_access_token(f"{header}.{forged}.{signature}")


class FakeSession:
    """Returns one stored user (or none) from scalar(); records commits."""

    def __init__(self, user: User | None) -> None:
        self.user = user
        self.commits = 0

    async def scalar(self, _stmt: Any) -> User | None:
        return self.user

    async def commit(self) -> None:
        self.commits += 1


def make_user(password: str) -> User:
    return User(
        id=uuid.uuid4(),
        email="ali@example.com",
        hashed_password=hash_password(password),
        full_name="Ali",
    )


async def test_authenticate_returns_user_for_right_password() -> None:
    user = make_user("correct horse")
    session = FakeSession(user)
    result = await authenticate(
        cast(AsyncSession, session), email="Ali@Example.com", password="correct horse"
    )
    assert result is user
    assert session.commits == 0  # fresh hash, no rehash needed


@pytest.mark.parametrize("stored", [make_user("correct horse"), None])
async def test_authenticate_rejects_wrong_password_or_unknown_email(stored: User | None) -> None:
    with pytest.raises(InvalidCredentialsError):
        await authenticate(
            cast(AsyncSession, FakeSession(stored)), email="ali@example.com", password="wrong"
        )
