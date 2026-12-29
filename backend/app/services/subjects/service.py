"""Create, list, rename and delete subjects. Every function is scoped to one user.

A subject that belongs to someone else behaves exactly like one that doesn't exist
(SubjectNotFoundError), so we never confirm that another student's subject exists.
"""

import uuid
from typing import Literal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models import Subject, User
from app.models.subject import SubjectKind

log = get_logger(__name__)

Group = Literal["current", "self_study", "previous"]


class SubjectNotFoundError(Exception):
    """No such subject for this user."""


class DuplicateSubjectError(Exception):
    """The user already has a subject with this name in the same group."""


class SemesterNotSetError(Exception):
    """A semester subject needs the student's current semester, which isn't set yet."""


def subject_group(subject: Subject, current_semester: int | None) -> Group:
    if subject.kind == "self_study":
        return "self_study"
    if current_semester is not None and subject.semester == current_semester:
        return "current"
    return "previous"


async def list_subjects(session: AsyncSession, user: User) -> list[Subject]:
    """The user's subjects: self-study first, then newest semester first, then by name."""
    stmt = (
        select(Subject)
        .where(Subject.user_id == user.id)
        .order_by(
            (Subject.kind == "semester"),
            Subject.semester.desc().nulls_first(),
            Subject.name,
        )
    )
    return list((await session.scalars(stmt)).all())


async def get_subject(session: AsyncSession, user: User, subject_id: uuid.UUID) -> Subject:
    subject = await session.scalar(
        select(Subject).where(Subject.id == subject_id, Subject.user_id == user.id)
    )
    if subject is None:
        raise SubjectNotFoundError
    return subject


async def _commit_or_duplicate(session: AsyncSession) -> None:
    try:
        await session.commit()
    except IntegrityError as exc:  # uq_subjects_user_group_name
        await session.rollback()
        raise DuplicateSubjectError from exc


async def create_subject(
    session: AsyncSession, user: User, *, name: str, kind: SubjectKind
) -> Subject:
    """Create a subject. A `semester` subject goes into the user's current semester."""
    if kind == "semester" and user.semester is None:
        raise SemesterNotSetError
    subject = Subject(
        user_id=user.id,
        name=name,
        kind=kind,
        semester=user.semester if kind == "semester" else None,
    )
    session.add(subject)
    await _commit_or_duplicate(session)
    await session.refresh(subject)
    log.info("subjects.created", user_id=str(user.id), subject_id=str(subject.id), kind=kind)
    return subject


async def rename_subject(
    session: AsyncSession, user: User, subject_id: uuid.UUID, *, name: str
) -> Subject:
    subject = await get_subject(session, user, subject_id)
    subject.name = name
    await _commit_or_duplicate(session)
    await session.refresh(subject)
    return subject


async def delete_subject(session: AsyncSession, user: User, subject_id: uuid.UUID) -> None:
    """Delete the subject. Its notes and chat go with it (ON DELETE CASCADE)."""
    subject = await get_subject(session, user, subject_id)
    await session.delete(subject)
    await session.commit()
    log.info("subjects.deleted", user_id=str(user.id), subject_id=str(subject_id))
