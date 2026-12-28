"""Login: check an email + password, and look up the user behind a token."""

import uuid

from anyio import to_thread
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models import User
from app.services.auth.passwords import hash_password, needs_rehash, verify_password
from app.services.auth.registration import normalize_email

log = get_logger(__name__)

# Verified against when the email is unknown, so "no such user" takes as long as
# "wrong password" and response times don't reveal which emails have accounts.
_DUMMY_HASH = hash_password("dummy password for timing")


class InvalidCredentialsError(Exception):
    """Unknown email or wrong password (deliberately not told apart)."""


async def authenticate(session: AsyncSession, *, email: str, password: str) -> User:
    """Return the user if the password is right, else raise InvalidCredentialsError."""
    user = await session.scalar(select(User).where(User.email == normalize_email(email)))
    hashed = user.hashed_password if user else _DUMMY_HASH
    ok = await to_thread.run_sync(verify_password, hashed, password)
    if user is None or not ok:
        log.info("auth.login_failed")
        raise InvalidCredentialsError

    if needs_rehash(user.hashed_password):  # hashing settings were strengthened since sign-up
        user.hashed_password = await to_thread.run_sync(hash_password, password)
        await session.commit()
    log.info("auth.logged_in", user_id=str(user.id))
    return user


async def get_user_by_id(session: AsyncSession, user_id: uuid.UUID) -> User | None:
    return await session.get(User, user_id)
