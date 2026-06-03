"""add_teacher_status_presentations

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-05-24
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE user_role ADD VALUE IF NOT EXISTS 'teacher'")

    op.execute("CREATE TYPE topic_status AS ENUM ('pending', 'approved', 'rejected')")

    op.add_column(
        "topics",
        sa.Column(
            "status",
            postgresql.ENUM("pending", "approved", "rejected", name="topic_status", create_type=False),
            nullable=False,
            server_default="approved",
        ),
    )
    op.add_column("topics", sa.Column("rejection_reason", sa.Text(), nullable=True))

    op.create_table(
        "presentations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("topic_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("file_url", sa.String(length=1000), nullable=False),
        sa.Column("file_name", sa.String(length=500), nullable=False),
        sa.Column("file_type", sa.String(length=100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["topic_id"], ["topics.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_presentations_id"), "presentations", ["id"], unique=False)


def downgrade() -> None:
    op.drop_table("presentations")
    op.drop_column("topics", "rejection_reason")
    op.drop_column("topics", "status")
    op.execute("DROP TYPE topic_status")
    # PostgreSQL does not support removing enum values; 'teacher' remains in user_role
