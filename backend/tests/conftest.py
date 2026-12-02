from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.exercises.models import ExercisePreset
from app.exercises.seed import EXERCISE_PRESETS
from app.main import app


@pytest.fixture(name="client")
def client_fixture():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(ExercisePreset(name=name, category=category) for name, category in EXERCISE_PRESETS)
        session.commit()

    def get_session_override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_session_override

    with patch("app.main.create_db_and_tables"):
        with TestClient(app) as client:
            yield client

    app.dependency_overrides.clear()
    SQLModel.metadata.drop_all(engine)
