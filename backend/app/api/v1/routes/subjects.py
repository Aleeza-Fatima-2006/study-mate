"""Subjects of the logged-in student. Another student's subject is always 404."""

import uuid

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.db.session import DbSession
from app.models import Subject
from app.schemas.subjects import SubjectCreate, SubjectRead, SubjectUpdate
from app.services.subjects import service
from app.services.subjects.service import (
    DuplicateSubjectError,
    SemesterNotSetError,
    SubjectNotFoundError,
)

router = APIRouter()

NOT_FOUND = HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")
DUPLICATE = HTTPException(
    status_code=status.HTTP_409_CONFLICT, detail="You already have a subject with this name"
)


def subject_read(subject: Subject, current_semester: int | None) -> SubjectRead:
    return SubjectRead.model_validate(
        {
            "id": subject.id,
            "name": subject.name,
            "kind": subject.kind,
            "semester": subject.semester,
            "archived": subject.archived,
            "group": service.subject_group(subject, current_semester),
            "created_at": subject.created_at,
        }
    )


@router.get("", response_model=list[SubjectRead])
async def list_subjects(user: CurrentUser, session: DbSession) -> list[SubjectRead]:
    return [subject_read(s, user.semester) for s in await service.list_subjects(session, user)]


@router.post("", response_model=SubjectRead, status_code=status.HTTP_201_CREATED)
async def create_subject(
    payload: SubjectCreate, user: CurrentUser, session: DbSession
) -> SubjectRead:
    try:
        subject = await service.create_subject(session, user, name=payload.name, kind=payload.kind)
    except SemesterNotSetError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Set your current semester on your profile first",
        ) from None
    except DuplicateSubjectError:
        raise DUPLICATE from None
    return subject_read(subject, user.semester)


@router.get("/{subject_id}", response_model=SubjectRead)
async def get_subject(subject_id: uuid.UUID, user: CurrentUser, session: DbSession) -> SubjectRead:
    try:
        return subject_read(await service.get_subject(session, user, subject_id), user.semester)
    except SubjectNotFoundError:
        raise NOT_FOUND from None


@router.patch("/{subject_id}", response_model=SubjectRead)
async def rename_subject(
    subject_id: uuid.UUID, payload: SubjectUpdate, user: CurrentUser, session: DbSession
) -> SubjectRead:
    try:
        subject = await service.rename_subject(session, user, subject_id, name=payload.name)
    except SubjectNotFoundError:
        raise NOT_FOUND from None
    except DuplicateSubjectError:
        raise DUPLICATE from None
    return subject_read(subject, user.semester)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subject(subject_id: uuid.UUID, user: CurrentUser, session: DbSession) -> None:
    """Delete the subject with all its notes and its chat."""
    try:
        await service.delete_subject(session, user, subject_id)
    except SubjectNotFoundError:
        raise NOT_FOUND from None
