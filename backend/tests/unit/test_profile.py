"""Profile schema validation and update_profile (fake session, no DB)."""

import uuid
from typing import Any, cast

import pytest
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.schemas.profile import ProfileUpdate
from app.services.profile.service import InvalidProfileUpdateError, update_profile


def test_update_trims_text_and_turns_blank_into_none() -> None:
    data = ProfileUpdate(university="  UoL  ", degree="   ").model_dump(exclude_unset=True)
    assert data == {"university": "UoL", "degree": None}


def test_interests_are_trimmed_and_deduplicated_ignoring_case() -> None:
    update = ProfileUpdate(interests=[" AI ", "Databases", "ai", "databases", "Maths"])
    assert update.interests == ["AI", "Databases", "Maths"]


@pytest.mark.parametrize(
    "bad",
    [
        {"semester": 0},
        {"semester": 13},
        {"interests": [""]},
        {"interests": ["x" * 51]},
        {"interests": [f"i{n}" for n in range(21)]},
        {"full_name": "   "},
    ],
)
def test_invalid_updates_are_rejected(bad: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        ProfileUpdate(**bad)


def test_only_sent_fields_are_included() -> None:
    assert ProfileUpdate(semester=3).model_dump(exclude_unset=True) == {"semester": 3}


class FakeSession:
    def __init__(self) -> None:
        self.commits = 0

    async def commit(self) -> None:
        self.commits += 1

    async def refresh(self, _obj: Any) -> None:
        pass


def make_user() -> User:
    return User(
        id=uuid.uuid4(),
        email="ali@example.com",
        hashed_password="x",
        full_name="Ali",
        semester=2,
        interests=["AI"],
    )


async def test_update_profile_applies_only_given_fields() -> None:
    user, session = make_user(), FakeSession()
    await update_profile(cast(AsyncSession, session), user, {"semester": 3, "degree": "BSCS"})
    assert (user.semester, user.degree, user.full_name, user.interests) == (
        3,
        "BSCS",
        "Ali",
        ["AI"],
    )
    assert session.commits == 1


async def test_update_profile_null_interests_means_empty_list() -> None:
    user = make_user()
    await update_profile(cast(AsyncSession, FakeSession()), user, {"interests": None})
    assert user.interests == []


@pytest.mark.parametrize(
    "changes", [{"email": "new@x.com"}, {"hashed_password": "x"}, {"full_name": None}]
)
async def test_update_profile_refuses_protected_or_required_fields(changes: dict[str, Any]) -> None:
    session = FakeSession()
    with pytest.raises(InvalidProfileUpdateError):
        await update_profile(cast(AsyncSession, session), make_user(), changes)
    assert session.commits == 0
