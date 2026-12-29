import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints

SubjectName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]

# Where the subject shows up on the home page:
#   current    = a university subject of the student's current semester
#   self_study = a side subject, kept across semesters
#   previous   = a university subject from another semester
SubjectGroup = Literal["current", "self_study", "previous"]


class SubjectCreate(BaseModel):
    name: SubjectName
    # A "semester" subject is placed in the student's current semester (set on the profile).
    kind: Literal["semester", "self_study"]


class SubjectUpdate(BaseModel):
    name: SubjectName


class SubjectRead(BaseModel):
    id: uuid.UUID
    name: str
    kind: Literal["semester", "self_study"]
    semester: int | None
    archived: bool
    group: SubjectGroup
    created_at: datetime
