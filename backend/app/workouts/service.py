import uuid
from datetime import date, datetime

from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.exercises.models import ExercisePreset
from app.workouts.models import Workout, WorkoutExercise, WorkoutType
from app.workouts.schemas import (
    WorkoutCreate,
    WorkoutExerciseCreate,
    WorkoutExerciseUpdate,
    WorkoutUpdate,
)


def _check_not_future(workout: Workout) -> None:
    if not workout.is_planned and not workout.is_template and workout.date > date.today():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Only planned workouts can have a future date",
        )


def _check_exercise(session: Session, exercise: WorkoutExercise) -> None:
    if exercise.exercise_preset_id is None and not exercise.custom_name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Either exercise_preset_id or custom_name must be set",
        )
    if exercise.exercise_preset_id is not None and session.get(ExercisePreset, exercise.exercise_preset_id) is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Unknown exercise preset")


def _get_or_404(session: Session, user_id: uuid.UUID, workout_id: uuid.UUID) -> Workout:
    workout = session.exec(select(Workout).where(Workout.id == workout_id, Workout.user_id == user_id)).first()
    if workout is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found")
    return workout


def _get_exercise_or_404(session: Session, user_id: uuid.UUID, exercise_id: uuid.UUID) -> WorkoutExercise:
    exercise = session.exec(
        select(WorkoutExercise).join(Workout).where(WorkoutExercise.id == exercise_id, Workout.user_id == user_id)
    ).first()
    if exercise is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise not found")
    return exercise


def create_workout(session: Session, user_id: uuid.UUID, data: WorkoutCreate) -> Workout:
    workout = Workout(user_id=user_id, **data.model_dump())
    _check_not_future(workout)
    session.add(workout)
    session.commit()
    session.refresh(workout)
    return workout


def list_workouts(
    session: Session,
    user_id: uuid.UUID,
    from_date: date | None = None,
    to_date: date | None = None,
    workout_type: WorkoutType | None = None,
    is_planned: bool | None = None,
    is_template: bool = False,
    skip: int = 0,
    limit: int = 20,
) -> list[Workout]:
    query = select(Workout).where(Workout.user_id == user_id, Workout.is_template == is_template)
    if from_date is not None:
        query = query.where(Workout.date >= from_date)
    if to_date is not None:
        query = query.where(Workout.date <= to_date)
    if workout_type is not None:
        query = query.where(Workout.type == workout_type)
    if is_planned is not None:
        query = query.where(Workout.is_planned == is_planned)
    query = query.order_by(Workout.date.desc(), Workout.created_at.desc()).offset(skip).limit(limit)
    return list(session.exec(query).all())


def get_workout(session: Session, user_id: uuid.UUID, workout_id: uuid.UUID) -> Workout:
    return _get_or_404(session, user_id, workout_id)


def update_workout(session: Session, user_id: uuid.UUID, workout_id: uuid.UUID, data: WorkoutUpdate) -> Workout:
    workout = _get_or_404(session, user_id, workout_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(workout, field, value)
    _check_not_future(workout)
    workout.updated_at = datetime.utcnow()
    session.add(workout)
    session.commit()
    session.refresh(workout)
    return workout


def delete_workout(session: Session, user_id: uuid.UUID, workout_id: uuid.UUID) -> None:
    workout = _get_or_404(session, user_id, workout_id)
    session.delete(workout)
    session.commit()


def add_exercise(
    session: Session, user_id: uuid.UUID, workout_id: uuid.UUID, data: WorkoutExerciseCreate
) -> WorkoutExercise:
    workout = _get_or_404(session, user_id, workout_id)
    exercise = WorkoutExercise(workout_id=workout.id, **data.model_dump())
    _check_exercise(session, exercise)
    session.add(exercise)
    session.commit()
    session.refresh(exercise)
    return exercise


def update_exercise(
    session: Session, user_id: uuid.UUID, exercise_id: uuid.UUID, data: WorkoutExerciseUpdate
) -> WorkoutExercise:
    exercise = _get_exercise_or_404(session, user_id, exercise_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(exercise, field, value)
    _check_exercise(session, exercise)
    exercise.updated_at = datetime.utcnow()
    session.add(exercise)
    session.commit()
    session.refresh(exercise)
    return exercise


def delete_exercise(session: Session, user_id: uuid.UUID, exercise_id: uuid.UUID) -> None:
    exercise = _get_exercise_or_404(session, user_id, exercise_id)
    session.delete(exercise)
    session.commit()


def save_as_template(session: Session, user_id: uuid.UUID, workout_id: uuid.UUID, template_name: str) -> Workout:
    source = _get_or_404(session, user_id, workout_id)
    template = Workout(
        user_id=user_id,
        date=source.date,
        type=source.type,
        duration_minutes=source.duration_minutes,
        rpe=source.rpe,
        notes=source.notes,
        is_template=True,
        template_name=template_name,
        exercises=[
            WorkoutExercise(
                exercise_preset_id=e.exercise_preset_id,
                custom_name=e.custom_name,
                sets=e.sets,
                reps=e.reps,
                weight_kg=e.weight_kg,
            )
            for e in source.exercises
        ],
    )
    session.add(template)
    session.commit()
    session.refresh(template)
    return template
