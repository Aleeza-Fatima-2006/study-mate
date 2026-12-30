import uuid
from typing import Annotated, Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.subjects import SubjectName, SubjectRead


class SemesterReviewRead(BaseModel):
    semester: int | None
    # University subjects from another semester that haven't been decided on yet.
    needs_review: list[SubjectRead]
    # False = nothing added for the current semester yet (the app should ask for subjects).
    has_current_subjects: bool


class ReviewDecision(BaseModel):
    subject_id: uuid.UUID
    action: Literal["keep", "delete_chat", "delete_subject"]


class SemesterReviewSubmit(BaseModel):
    decisions: Annotated[list[ReviewDecision], Field(max_length=200)] = []
    # Names of this semester's new subjects.
    new_subjects: Annotated[list[SubjectName], Field(max_length=50)] = []

    @field_validator("decisions")
    @classmethod
    def _one_decision_per_subject(cls, v: list[ReviewDecision]) -> list[ReviewDecision]:
        ids = [d.subject_id for d in v]
        if len(ids) != len(set(ids)):
            raise ValueError("each subject can only have one decision")
        return v

    @field_validator("new_subjects")
    @classmethod
    def _no_repeated_names(cls, v: list[str]) -> list[str]:
        lowered = [n.lower() for n in v]
        if len(lowered) != len(set(lowered)):
            raise ValueError("the same new subject name is listed twice")
        return v
