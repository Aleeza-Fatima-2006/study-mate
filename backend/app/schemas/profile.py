from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from app.models.user import MAX_SEMESTER, MIN_SEMESTER

OptionalText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] | None
Interest = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


class ProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: str
    full_name: str
    university: str | None
    degree: str | None
    semester: int | None
    interests: list[str]


class ProfileUpdate(BaseModel):
    """PATCH: only the fields sent are changed. Send `null` to clear one."""

    full_name: (
        Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
        | None
    ) = None
    university: OptionalText = None
    degree: OptionalText = None
    semester: Annotated[int, Field(ge=MIN_SEMESTER, le=MAX_SEMESTER)] | None = None
    interests: Annotated[list[Interest], Field(max_length=20)] | None = None

    @field_validator("university", "degree")
    @classmethod
    def _blank_is_none(cls, v: str | None) -> str | None:
        return v or None

    @field_validator("interests")
    @classmethod
    def _dedupe(cls, v: list[str] | None) -> list[str] | None:
        """Drop repeats, ignoring case, keeping the first spelling and the order."""
        if v is None:
            return None
        seen: set[str] = set()
        unique: list[str] = []
        for interest in v:
            if interest.lower() not in seen:
                seen.add(interest.lower())
                unique.append(interest)
        return unique
