"""Shared FastAPI dependencies for routes."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from app.core.config import get_settings
from app.db.session import DbSession
from app.models import User
from app.services.auth.login import get_user_by_id
from app.services.auth.tokens import InvalidTokenError, decode_access_token


async def get_current_user(request: Request, session: DbSession) -> User:
    """The logged-in user, from the session cookie. 401 if missing, invalid or expired."""
    unauthorized = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not logged in")
    token = request.cookies.get(get_settings().auth_cookie_name)
    if not token:
        raise unauthorized
    try:
        user_id = decode_access_token(token)
    except InvalidTokenError:
        raise unauthorized from None
    user = await get_user_by_id(session, user_id)
    if user is None:  # account deleted after the token was issued
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
