from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth.router import router as auth_router
from app.config import settings
from app.cycles import models as cycle_models  # noqa: F401
from app.cycles.router import router as cycles_router
from app.database import create_db_and_tables
from app.exercises.router import router as exercises_router
from app.users import models as user_models  # noqa: F401
from app.workouts.router import router as workouts_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(cycles_router, prefix="/api/v1/cycles", tags=["cycles"])
app.include_router(workouts_router, prefix="/api/v1/workouts", tags=["workouts"])
app.include_router(exercises_router, prefix="/api/v1/exercises", tags=["exercises"])


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": "0.1.0"}
