"""Semester review (features/subjects-and-semesters.md, Step 5).

"Needs review" is worked out from the data, never stored as a flag: a university subject
from another semester that hasn't been archived yet. So the question keeps coming back until
it's answered, even after the app is closed. Self-study subjects are never part of it.
"""

import uuid
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models import ChatMessage, Subject, User

log = get_logger(__name__)

Action = Literal["keep", "delete_chat", "delete_subject"]


class SemesterNotSetError(Exception):
    """The review needs the student's current semester."""


class SubjectNotInReviewError(Exception):
    """A decision names a subject that isn't waiting for review (e.g. self-study)."""

    def __init__(self, subject: Subject) -> None:
        super().__init__(subject.name)
        self.subject = subject


class UnknownSubjectError(Exception):
    """A decision names a subject that doesn't exist for this user."""


class DuplicateNewSubjectError(Exception):
    """A new subject's name is already used in the current semester."""


@dataclass(frozen=True, slots=True)
class Review:
    semester: int | None
    needs_review: list[Subject]
    has_current_subjects: bool


@dataclass(frozen=True, slots=True)
class Decision:
    subject_id: uuid.UUID
    action: Action


def needs_review(subject: Subject, current_semester: int | None) -> bool:
    return (
        current_semester is not None
        and subject.kind == "semester"
        and subject.semester != current_semester
        and not subject.archived
    )


async def get_review(session: AsyncSession, user: User) -> Review:
    subjects = list(
        (
            await session.scalars(
                select(Subject)
                .where(Subject.user_id == user.id, Subject.kind == "semester")
                .order_by(Subject.semester.desc(), Subject.name)
            )
        ).all()
    )
    return Review(
        semester=user.semester,
        needs_review=[s for s in subjects if needs_review(s, user.semester)],
        has_current_subjects=any(s.semester == user.semester for s in subjects),
    )


async def submit_review(
    session: AsyncSession,
    user: User,
    *,
    decisions: Sequence[Decision],
    new_subjects: Sequence[str],
) -> Review:
    """Apply every decision and add the new semester's subjects, all or nothing.

    keep           -> archived (stays under "previous semesters", chat and notes kept)
    delete_chat    -> its chat messages are deleted, then archived (notes kept)
    delete_subject -> deleted with its notes and chat (cascade)

    Subjects not mentioned keep waiting for review.
    """
    if user.semester is None:
        raise SemesterNotSetError

    ids = [d.subject_id for d in decisions]
    found = {
        s.id: s
        for s in (
            await session.scalars(
                select(Subject).where(Subject.user_id == user.id, Subject.id.in_(ids))
            )
        ).all()
    }
    for decision in decisions:
        subject = found.get(decision.subject_id)
        if subject is None:
            raise UnknownSubjectError
        if not needs_review(subject, user.semester):
            raise SubjectNotInReviewError(subject)

    try:
        for decision in decisions:
            subject = found[decision.subject_id]
            if decision.action == "delete_subject":
                await session.delete(subject)
                continue
            if decision.action == "delete_chat":
                await session.execute(
                    delete(ChatMessage).where(ChatMessage.subject_id == subject.id)
                )
            subject.archived = True

        for name in new_subjects:
            session.add(
                Subject(user_id=user.id, name=name, kind="semester", semester=user.semester)
            )
        await session.commit()
    except IntegrityError as exc:  # uq_subjects_user_group_name
        await session.rollback()
        raise DuplicateNewSubjectError from exc

    log.info(
        "semester.reviewed",
        user_id=str(user.id),
        semester=user.semester,
        kept=sum(d.action == "keep" for d in decisions),
        chats_deleted=sum(d.action == "delete_chat" for d in decisions),
        subjects_deleted=sum(d.action == "delete_subject" for d in decisions),
        added=len(new_subjects),
    )
    return await get_review(session, user)
