from fastapi import APIRouter, HTTPException, Response, status

from app.api.deps import CurrentUser
from app.core.config import get_settings
from app.db.session import DbSession
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest, UserRead
from app.services.auth.login import InvalidCredentialsError, authenticate
from app.services.auth.registration import EmailAlreadyRegisteredError, register_user
from app.services.auth.tokens import create_access_token

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, session: DbSession) -> User:
    """Create a student account. The password is stored only as an Argon2id hash."""
    try:
        return await register_user(
            session,
            email=payload.email,
            password=payload.password,
            full_name=payload.full_name,
        )
    except EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email is already registered"
        ) from None


@router.post("/login", response_model=UserRead)
async def login(payload: LoginRequest, session: DbSession, response: Response) -> User:
    """Check email + password and set the httpOnly session cookie (ADR-0006)."""
    try:
        user = await authenticate(session, email=payload.email, password=payload.password)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password"
        ) from None

    settings = get_settings()
    response.set_cookie(
        key=settings.auth_cookie_name,
        value=create_access_token(user.id),
        max_age=settings.auth_token_expire_minutes * 60,
        httponly=True,  # page JavaScript can't read it, so injected scripts can't steal it
        secure=settings.auth_cookie_secure,
        samesite="lax",  # not sent on cross-site POSTs (CSRF protection)
        path="/",
    )
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response) -> None:
    """Delete the session cookie. (JavaScript can't, because it's httpOnly.)"""
    settings = get_settings()
    response.delete_cookie(
        key=settings.auth_cookie_name,
        path="/",
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite="lax",
    )


@router.get("/me", response_model=UserRead)
async def me(user: CurrentUser) -> User:
    """The logged-in user. 401 if not logged in."""
    return user
