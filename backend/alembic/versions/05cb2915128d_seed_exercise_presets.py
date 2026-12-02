"""seed exercise presets

Revision ID: 05cb2915128d
Revises: ebcd0d5ff93e
Create Date: 2026-12-02 13:43:04.740172

"""

from collections.abc import Sequence
from datetime import datetime
from uuid import uuid4

import sqlalchemy as sa

from alembic import op
from app.exercises.seed import EXERCISE_PRESETS

# revision identifiers, used by Alembic.
revision: str = "05cb2915128d"
down_revision: str | Sequence[str] | None = "ebcd0d5ff93e"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

exercisepreset = sa.table(
    "exercisepreset",
    sa.column("id", sa.Uuid()),
    sa.column("name", sa.String()),
    sa.column("category", sa.String()),
    sa.column("created_at", sa.DateTime()),
)


def upgrade() -> None:
    """Insert exercise presets."""
    now = datetime.utcnow()
    op.bulk_insert(
        exercisepreset,
        [{"id": uuid4(), "name": name, "category": category, "created_at": now} for name, category in EXERCISE_PRESETS],
    )


def downgrade() -> None:
    """Remove exercise presets."""
    op.execute(exercisepreset.delete().where(exercisepreset.c.name.in_([name for name, _ in EXERCISE_PRESETS])))
