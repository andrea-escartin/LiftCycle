import uuid
from datetime import date

from sqlmodel import SQLModel


class ExercisePresetRead(SQLModel):
    id: uuid.UUID
    name: str
    category: str


class LastLoggedRead(SQLModel):
    date: date
    sets: int | None
    reps: int | None
    weight_kg: float | None
