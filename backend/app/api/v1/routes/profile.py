from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.db.session import DbSession
from app.models import User
from app.schemas.profile import ProfileRead, ProfileUpdate
from app.services.profile.service import InvalidProfileUpdateError, update_profile

router = APIRouter()


@router.get("", response_model=ProfileRead)
async def get_profile(user: CurrentUser) -> User:
    """The logged-in student's profile."""
    return user


@router.patch("", response_model=ProfileRead)
async def patch_profile(payload: ProfileUpdate, user: CurrentUser, session: DbSession) -> User:
    """Change only the fields sent. A new `semester` should be followed by the semester review."""
    try:
        return await update_profile(session, user, payload.model_dump(exclude_unset=True))
    except InvalidProfileUpdateError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
        ) from None
