from fastapi import APIRouter, HTTPException, status

from app.db.session import DbSession
from app.models import User
from app.schemas.auth import RegisterRequest, UserRead
from app.services.auth.registration import EmailAlreadyRegisteredError, register_user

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
