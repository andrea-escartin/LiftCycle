import uuid
from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status
from sqlmodel import Session

from app.auth.dependencies import get_current_user
from app.database import get_session
from app.users.models import User
from app.workouts.models import WorkoutType
from app.workouts.schemas import (
    SaveAsTemplate,
    WorkoutCreate,
    WorkoutDetail,
    WorkoutExerciseCreate,
    WorkoutExerciseRead,
    WorkoutExerciseUpdate,
    WorkoutRead,
    WorkoutUpdate,
)
from app.workouts.service import (
    add_exercise,
    create_workout,
    delete_exercise,
    delete_workout,
    get_workout,
    list_workouts,
    save_as_template,
    update_exercise,
    update_workout,
)

router = APIRouter()


@router.post("/", response_model=WorkoutDetail, status_code=status.HTTP_201_CREATED)
def create(
    data: WorkoutCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> WorkoutDetail:
    return create_workout(session, current_user.id, data)


@router.get("/", response_model=list[WorkoutRead])
def list_all(
    from_date: date | None = Query(default=None, alias="from"),
    to_date: date | None = Query(default=None, alias="to"),
    workout_type: WorkoutType | None = Query(default=None, alias="type"),
    is_planned: bool | None = None,
    is_template: bool = False,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[WorkoutRead]:
    return list_workouts(
        session, current_user.id, from_date, to_date, workout_type, is_planned, is_template, skip, limit
    )


@router.patch("/exercises/{exercise_id}", response_model=WorkoutExerciseRead)
def patch_exercise(
    exercise_id: uuid.UUID,
    data: WorkoutExerciseUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> WorkoutExerciseRead:
    return update_exercise(session, current_user.id, exercise_id, data)


@router.delete("/exercises/{exercise_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def remove_exercise(
    exercise_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> None:
    delete_exercise(session, current_user.id, exercise_id)


@router.get("/{workout_id}", response_model=WorkoutDetail)
def read_workout(
    workout_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> WorkoutDetail:
    return get_workout(session, current_user.id, workout_id)


@router.patch("/{workout_id}", response_model=WorkoutDetail)
def patch_workout(
    workout_id: uuid.UUID,
    data: WorkoutUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> WorkoutDetail:
    return update_workout(session, current_user.id, workout_id, data)


@router.delete("/{workout_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def remove_workout(
    workout_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> None:
    delete_workout(session, current_user.id, workout_id)


@router.post("/{workout_id}/exercises", response_model=WorkoutExerciseRead, status_code=status.HTTP_201_CREATED)
def create_exercise(
    workout_id: uuid.UUID,
    data: WorkoutExerciseCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> WorkoutExerciseRead:
    return add_exercise(session, current_user.id, workout_id, data)


@router.post("/{workout_id}/save-as-template", response_model=WorkoutDetail, status_code=status.HTTP_201_CREATED)
def create_template(
    workout_id: uuid.UUID,
    data: SaveAsTemplate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> WorkoutDetail:
    return save_as_template(session, current_user.id, workout_id, data.template_name)
