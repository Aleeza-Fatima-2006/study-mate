"""Subject grouping and create_subject rules (fake session, no DB)."""

import uuid
from typing import Any, cast

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Subject, User
from app.services.subjects.service import (
    DuplicateSubjectError,
    SemesterNotSetError,
    create_subject,
    subject_group,
)


def subject(kind: str, semester: int | None) -> Subject:
    return Subject(user_id=uuid.uuid4(), name="X", kind=kind, semester=semester)


@pytest.mark.parametrize(
    ("kind", "subject_semester", "current", "group"),
    [
        ("self_study", None, 3, "self_study"),
        ("self_study", None, None, "self_study"),
        ("semester", 3, 3, "current"),
        ("semester", 2, 3, "previous"),
        ("semester", 4, 3, "previous"),  # e.g. the student corrected their semester downwards
        ("semester", 3, None, "previous"),
    ],
)
def test_subject_group(
    kind: str, subject_semester: int | None, current: int | None, group: str
) -> None:
    assert subject_group(subject(kind, subject_semester), current) == group


class FakeSession:
    def __init__(self, *, duplicate: bool = False) -> None:
        self.duplicate = duplicate
        self.added: list[Subject] = []
        self.rolled_back = False

    def add(self, obj: Subject) -> None:
        self.added.append(obj)

    async def commit(self) -> None:
        if self.duplicate:
            raise IntegrityError("INSERT", {}, Exception("uq_subjects_user_group_name"))

    async def rollback(self) -> None:
        self.rolled_back = True

    async def refresh(self, _obj: Any) -> None:
        pass


def user(semester: int | None) -> User:
    return User(
        id=uuid.uuid4(), email="a@x.com", hashed_password="x", full_name="A", semester=semester
    )


async def test_semester_subject_takes_the_current_semester() -> None:
    session = FakeSession()
    created = await create_subject(cast(AsyncSession, session), user(3), name="DB", kind="semester")
    assert (created.kind, created.semester) == ("semester", 3)


async def test_self_study_subject_has_no_semester() -> None:
    created = await create_subject(
        cast(AsyncSession, FakeSession()), user(3), name="Guitar", kind="self_study"
    )
    assert created.semester is None


async def test_semester_subject_needs_a_semester_on_the_profile() -> None:
    session = FakeSession()
    with pytest.raises(SemesterNotSetError):
        await create_subject(cast(AsyncSession, session), user(None), name="DB", kind="semester")
    assert session.added == []


async def test_self_study_works_without_a_semester() -> None:
    created = await create_subject(
        cast(AsyncSession, FakeSession()), user(None), name="Guitar", kind="self_study"
    )
    assert created.kind == "self_study"


async def test_duplicate_name_raises_and_rolls_back() -> None:
    session = FakeSession(duplicate=True)
    with pytest.raises(DuplicateSubjectError):
        await create_subject(cast(AsyncSession, session), user(3), name="DB", kind="semester")
    assert session.rolled_back
