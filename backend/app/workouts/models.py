import uuid
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import uuid4

from sqlmodel import Field, Relationship, SQLModel


class WorkoutType(StrEnum):
    STRENGTH = "strength"
    CARDIO = "cardio"
    HIIT = "hiit"
    YOGA = "yoga"
    SPORT = "sport"
    WALK_HIKE = "walk_hike"
    OTHER = "other"


class Workout(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", ondelete="CASCADE", index=True)
    date: date
    type: WorkoutType
    duration_minutes: int
    rpe: int | None = None
    notes: str | None = None
    is_planned: bool = False
    is_template: bool = False
    template_name: str | None = Field(default=None, max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    exercises: list["WorkoutExercise"] = Relationship(back_populates="workout", cascade_delete=True)


class WorkoutExercise(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid4, primary_key=True)
    workout_id: uuid.UUID = Field(foreign_key="workout.id", ondelete="CASCADE", index=True)
    exercise_preset_id: uuid.UUID | None = Field(default=None, foreign_key="exercisepreset.id")
    custom_name: str | None = Field(default=None, max_length=255)
    sets: int | None = None
    reps: int | None = None
    weight_kg: Decimal | None = Field(default=None, max_digits=6, decimal_places=2)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    workout: Workout = Relationship(back_populates="exercises")
