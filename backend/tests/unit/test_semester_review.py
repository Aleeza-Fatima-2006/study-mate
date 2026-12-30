"""Semester review rules without a database."""

import uuid
from typing import cast

import pytest
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Subject, User
from app.schemas.semester import SemesterReviewSubmit
from app.services.semester.service import SemesterNotSetError, needs_review, submit_review


def subject(kind: str, semester: int | None, *, archived: bool = False) -> Subject:
    return Subject(user_id=uuid.uuid4(), name="X", kind=kind, semester=semester, archived=archived)


@pytest.mark.parametrize(
    ("s", "current", "expected"),
    [
        (subject("semester", 3), 4, True),  # an old semester, not decided yet
        (subject("semester", 3, archived=True), 4, False),  # already kept
        (subject("semester", 4), 4, False),  # the current semester
        (subject("self_study", None), 4, False),  # self-study: never reviewed
        (subject("semester", 3), None, False),  # no current semester to compare with
        (subject("semester", 5), 4, True),  # semester corrected downwards
    ],
)
def test_needs_review(s: Subject, current: int | None, expected: bool) -> None:
    assert needs_review(s, current) is expected


def test_one_decision_per_subject() -> None:
    sid = str(uuid.uuid4())
    with pytest.raises(ValidationError):
        SemesterReviewSubmit.model_validate(
            {
                "decisions": [
                    {"subject_id": sid, "action": "keep"},
                    {"subject_id": sid, "action": "delete_subject"},
                ]
            }
        )


def test_new_subject_names_must_differ_ignoring_case() -> None:
    with pytest.raises(ValidationError):
        SemesterReviewSubmit(new_subjects=["Compilers", "compilers "])


def test_unknown_action_is_rejected() -> None:
    with pytest.raises(ValidationError):
        SemesterReviewSubmit.model_validate(
            {"decisions": [{"subject_id": str(uuid.uuid4()), "action": "archive"}]}
        )


async def test_review_needs_a_current_semester() -> None:
    user = User(id=uuid.uuid4(), email="a@x.com", hashed_password="x", full_name="A")
    with pytest.raises(SemesterNotSetError):
        await submit_review(cast(AsyncSession, object()), user, decisions=[], new_subjects=[])
