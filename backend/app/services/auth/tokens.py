"""Login tokens: signed JWTs that say "this request is from user X" (ADR-0006).

A token holds only the user id (`sub`) and its issue/expiry times, never a password or email.
Anyone holding the secret key can mint tokens, so the key must stay out of code and logs.
"""

import uuid
from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import get_settings

_ALGORITHM = "HS256"


class InvalidTokenError(Exception):
    """The token is missing, malformed, badly signed or expired."""


def _secret() -> str:
    key = get_settings().auth_secret_key
    assert key is not None  # Settings fills a fallback or refuses to start
    return key.get_secret_value()


def create_access_token(user_id: uuid.UUID, *, now: datetime | None = None) -> str:
    issued = now or datetime.now(UTC)
    expires = issued + timedelta(minutes=get_settings().auth_token_expire_minutes)
    claims = {"sub": str(user_id), "iat": issued, "exp": expires}
    return jwt.encode(claims, _secret(), algorithm=_ALGORITHM)


def decode_access_token(token: str) -> uuid.UUID:
    """Return the user id in a valid token, or raise InvalidTokenError."""
    try:
        claims = jwt.decode(
            token, _secret(), algorithms=[_ALGORITHM], options={"require": ["sub", "exp"]}
        )
        return uuid.UUID(claims["sub"])
    except (jwt.PyJWTError, ValueError) as exc:
        raise InvalidTokenError from exc
