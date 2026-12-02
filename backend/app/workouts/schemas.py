import datetime as dt
import uuid
from decimal import Decimal

from pydantic import field_validator
from sqlmodel import Field, SQLModel

from app.workouts.models import WorkoutType


class WorkoutCreate(SQLModel):
    date: dt.date = Field(default_factory=dt.date.today)
    type: WorkoutType
    duration_minutes: int = Field(gt=0)
    rpe: int | None = Field(default=None, ge=1, le=10)
    notes: str | None = None
    is_planned: bool = False


class WorkoutUpdate(SQLModel):
    date: dt.date | None = None
    type: WorkoutType | None = None
    duration_minutes: int | None = Field(default=None, gt=0)
    rpe: int | None = Field(default=None, ge=1, le=10)
    notes: str | None = None
    is_planned: bool | None = None
    template_name: str | None = Field(default=None, max_length=255)

    @field_validator("date", "type", "duration_minutes", "is_planned")
    @classmethod
    def not_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("cannot be null")
        return value


class WorkoutRead(SQLModel):
    id: uuid.UUID
    user_id: uuid.UUID
    date: dt.date
    type: WorkoutType
    duration_minutes: int
    rpe: int | None
    notes: str | None
    is_planned: bool
    is_template: bool
    template_name: str | None
    created_at: dt.datetime
    updated_at: dt.datetime


class WorkoutExerciseCreate(SQLModel):
    exercise_preset_id: uuid.UUID | None = None
    custom_name: str | None = Field(default=None, max_length=255)
    sets: int | None = Field(default=None, ge=0)
    reps: int | None = Field(default=None, ge=0)
    weight_kg: Decimal | None = Field(default=None, ge=0, max_digits=6, decimal_places=2)


class WorkoutExerciseUpdate(WorkoutExerciseCreate):
    pass


class WorkoutExerciseRead(SQLModel):
    id: uuid.UUID
    workout_id: uuid.UUID
    exercise_preset_id: uuid.UUID | None
    custom_name: str | None
    sets: int | None
    reps: int | None
    weight_kg: float | None
    created_at: dt.datetime
    updated_at: dt.datetime


class WorkoutDetail(WorkoutRead):
    exercises: list[WorkoutExerciseRead]


class SaveAsTemplate(SQLModel):
    template_name: str = Field(min_length=1, max_length=255)
