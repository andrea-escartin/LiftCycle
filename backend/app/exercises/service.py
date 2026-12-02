import uuid

from fastapi import HTTPException, status
from sqlmodel import Session, select

from app.exercises.models import ExercisePreset
from app.exercises.schemas import LastLoggedRead
from app.workouts.models import Workout, WorkoutExercise


def list_presets(session: Session) -> list[ExercisePreset]:
    return list(session.exec(select(ExercisePreset).order_by(ExercisePreset.category, ExercisePreset.name)).all())


def get_last_logged(session: Session, user_id: uuid.UUID, preset_id: uuid.UUID) -> LastLoggedRead | None:
    if session.get(ExercisePreset, preset_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise preset not found")

    row = session.exec(
        select(WorkoutExercise, Workout.date)
        .join(Workout)
        .where(
            Workout.user_id == user_id,
            WorkoutExercise.exercise_preset_id == preset_id,
            Workout.is_planned == False,  # noqa: E712
            Workout.is_template == False,  # noqa: E712
        )
        .order_by(Workout.date.desc(), WorkoutExercise.created_at.desc())
    ).first()
    if row is None:
        return None

    exercise, workout_date = row
    return LastLoggedRead(date=workout_date, sets=exercise.sets, reps=exercise.reps, weight_kg=exercise.weight_kg)
