"""Semester review: decide what happens to old-semester subjects and add the new ones."""

from fastapi import APIRouter, HTTPException, status

from app.api.deps import CurrentUser
from app.api.v1.routes.subjects import subject_read
from app.db.session import DbSession
from app.schemas.semester import SemesterReviewRead, SemesterReviewSubmit
from app.services.semester import service
from app.services.semester.service import (
    Decision,
    DuplicateNewSubjectError,
    Review,
    SemesterNotSetError,
    SubjectNotInReviewError,
    UnknownSubjectError,
)

router = APIRouter()


def _read(review: Review) -> SemesterReviewRead:
    return SemesterReviewRead(
        semester=review.semester,
        needs_review=[subject_read(s, review.semester) for s in review.needs_review],
        has_current_subjects=review.has_current_subjects,
    )


@router.get("/review", response_model=SemesterReviewRead)
async def get_review(user: CurrentUser, session: DbSession) -> SemesterReviewRead:
    """What still needs deciding after a semester change. Self-study subjects never appear."""
    return _read(await service.get_review(session, user))


@router.post("/review", response_model=SemesterReviewRead)
async def submit_review(
    payload: SemesterReviewSubmit, user: CurrentUser, session: DbSession
) -> SemesterReviewRead:
    """Apply all decisions and add the new subjects in one go (all or nothing)."""
    try:
        review = await service.submit_review(
            session,
            user,
            decisions=[Decision(d.subject_id, d.action) for d in payload.decisions],
            new_subjects=payload.new_subjects,
        )
    except SemesterNotSetError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Set your current semester on your profile first",
        ) from None
    except UnknownSubjectError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found"
        ) from None
    except SubjectNotInReviewError as exc:
        reason = (
            "self-study subjects aren't part of the semester review"
            if exc.subject.kind == "self_study"
            else "it isn't waiting for review"
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f'"{exc.subject.name}" can\'t be reviewed: {reason}',
        ) from None
    except DuplicateNewSubjectError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You already have a subject with one of these names this semester",
        ) from None
    return _read(review)
