"""add check-in sessions

Revision ID: 0002_checkins
Revises: 0001_initial
Create Date: 2026-05-26
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_checkins"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "checkin_sessions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        sa.Column("current_step", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("result_json", sa.JSON()),
        sa.Column("created_at", sa.DateTime()),
        sa.Column("completed_at", sa.DateTime()),
    )
    op.create_index("ix_checkin_sessions_user_id", "checkin_sessions", ["user_id"])

    op.create_table(
        "checkin_answers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("session_id", sa.Integer(), sa.ForeignKey("checkin_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("question_key", sa.String(length=64), nullable=False),
        sa.Column("answer_value", sa.String(length=255), nullable=False),
        sa.Column("answer_label", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime()),
    )
    op.create_index("ix_checkin_answers_session_id", "checkin_answers", ["session_id"])


def downgrade() -> None:
    op.drop_index("ix_checkin_answers_session_id", table_name="checkin_answers")
    op.drop_table("checkin_answers")
    op.drop_index("ix_checkin_sessions_user_id", table_name="checkin_sessions")
    op.drop_table("checkin_sessions")
