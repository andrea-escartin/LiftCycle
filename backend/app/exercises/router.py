import uuid

from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.auth.dependencies import get_current_user
from app.database import get_session
from app.exercises.schemas import ExercisePresetRead, LastLoggedRead
from app.exercises.service import get_last_logged, list_presets
from app.users.models import User

router = APIRouter()


@router.get("/presets", response_model=list[ExercisePresetRead])
def read_presets(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[ExercisePresetRead]:
    return list_presets(session)


@router.get("/presets/{preset_id}/last-logged", response_model=LastLoggedRead | None)
def read_last_logged(
    preset_id: uuid.UUID,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> LastLoggedRead | None:
    return get_last_logged(session, current_user.id, preset_id)
