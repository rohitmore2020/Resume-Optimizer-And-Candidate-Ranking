"""Empty baseline for the RankForge schema.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-08-14
"""

from collections.abc import Sequence

revision: str = "0001_baseline"
down_revision: str | None = None
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Reserve Alembic history for Phase 4 schema migrations."""


def downgrade() -> None:
    """The baseline contains no schema changes."""
