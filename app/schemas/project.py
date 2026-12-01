
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str:
        if value is None:
            raise ValueError("Project name cannot be null")
        return value


class ProjectRead(BaseModel):
    id: int
    name: str
    description: str | None
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
