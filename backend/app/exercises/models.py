import uuid
from datetime import datetime
from uuid import uuid4

from sqlmodel import Field, SQLModel


class ExercisePreset(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid4, primary_key=True)
    name: str = Field(max_length=255, unique=True)
    category: str = Field(max_length=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)
