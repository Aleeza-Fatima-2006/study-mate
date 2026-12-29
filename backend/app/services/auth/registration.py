"""Registration: create a user account with a hashed password."""

from anyio import to_thread
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models import User
from app.services.auth.passwords import hash_password

log = get_logger(__name__)


class EmailAlreadyRegisteredError(Exception):
    """An account with this email already exists."""


def normalize_email(email: str) -> str:
    """Trim and lowercase, so "Ali@X.com " and "ali@x.com" are the same account."""
    return email.strip().lower()


async def register_user(
    session: AsyncSession, *, email: str, password: str, full_name: str
) -> User:
    """Create and return a new user. Raises EmailAlreadyRegisteredError on a duplicate email."""
    # Hashing takes ~50 ms of CPU; a worker thread keeps the event loop free.
    hashed = await to_thread.run_sync(hash_password, password)
    user = User(email=normalize_email(email), hashed_password=hashed, full_name=full_name)
    session.add(user)
    try:
        # The unique constraint is the real check, so two simultaneous sign-ups can't both win.
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise EmailAlreadyRegisteredError from exc
    await session.refresh(user)
    log.info("auth.registered", user_id=str(user.id))
    return user
