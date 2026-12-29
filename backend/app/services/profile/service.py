"""Read and update the logged-in student's profile."""

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models import User

log = get_logger(__name__)

EDITABLE_FIELDS = frozenset({"full_name", "university", "degree", "semester", "interests"})


class InvalidProfileUpdateError(Exception):
    """An update tried to change a field that isn't editable, or clear a required one."""


async def update_profile(session: AsyncSession, user: User, changes: dict[str, Any]) -> User:
    """Apply only the given fields. Returns the updated user.

    Raises InvalidProfileUpdateError for unknown fields or for clearing `full_name`.
    """
    unknown = changes.keys() - EDITABLE_FIELDS
    if unknown:
        raise InvalidProfileUpdateError(f"Not editable: {', '.join(sorted(unknown))}")
    if "full_name" in changes and not changes["full_name"]:
        raise InvalidProfileUpdateError("Full name can't be empty")
    if "interests" in changes and changes["interests"] is None:
        changes = {**changes, "interests": []}

    old_semester = user.semester
    for field, value in changes.items():
        setattr(user, field, value)
    await session.commit()
    await session.refresh(user)
    log.info(
        "profile.updated",
        user_id=str(user.id),
        fields=sorted(changes),
        semester_changed=user.semester != old_semester,
    )
    return user
