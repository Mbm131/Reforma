"""initial Re:Forma schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-05-20
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("username", sa.String(length=255)),
        sa.Column("first_name", sa.String(length=255)),
        sa.Column("last_name", sa.String(length=255)),
        sa.Column("language_code", sa.String(length=16)),
        sa.Column("hrf_balance", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime()),
        sa.Column("updated_at", sa.DateTime()),
        sa.Column("last_active_at", sa.DateTime()),
        sa.UniqueConstraint("telegram_id"),
    )
    op.create_index("ix_users_telegram_id", "users", ["telegram_id"])

    op.create_table(
        "psychological_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("energy_level", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("stress_level", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("mood_level", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("openness", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("conscientiousness", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("extraversion", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("agreeableness", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("neuroticism", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("resilience", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("self_efficacy", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("main_triggers", sa.JSON()),
        sa.Column("cognitive_distortions", sa.JSON()),
        sa.Column("psychological_barriers", sa.JSON()),
        sa.Column("goals", sa.JSON()),
        sa.Column("motivators", sa.JSON()),
        sa.Column("sleep_notes", sa.JSON()),
        sa.Column("body_notes", sa.JSON()),
        sa.Column("nutrition_notes", sa.JSON()),
        sa.Column("confidence_json", sa.JSON()),
        sa.Column("created_at", sa.DateTime()),
        sa.Column("updated_at", sa.DateTime()),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index("ix_psychological_profiles_user_id", "psychological_profiles", ["user_id"])

    op.create_table(
        "messages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("analysis_json", sa.JSON()),
        sa.Column("created_at", sa.DateTime()),
    )
    op.create_index("ix_messages_user_id", "messages", ["user_id"])

    op.create_table(
        "tasks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("task_type", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="pending"),
        sa.Column("scheduled_at", sa.DateTime(), nullable=False),
        sa.Column("completed_at", sa.DateTime()),
        sa.Column("hrf_reward", sa.Integer(), nullable=False, server_default="5"),
        sa.Column("created_at", sa.DateTime()),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_tasks_user_id", "tasks", ["user_id"])
    op.create_index("ix_tasks_scheduled_at", "tasks", ["scheduled_at"])

    op.create_table(
        "recommendations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("recommendation_type", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("evidence_level", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("source_notes", sa.Text()),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="suggested"),
        sa.Column("created_at", sa.DateTime()),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_recommendations_user_id", "recommendations", ["user_id"])

    op.create_table(
        "hrf_transactions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=False),
        sa.Column("related_task_id", sa.Integer(), sa.ForeignKey("tasks.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime()),
    )
    op.create_index("ix_hrf_transactions_user_id", "hrf_transactions", ["user_id"])


def downgrade() -> None:
    op.drop_table("hrf_transactions")
    op.drop_table("recommendations")
    op.drop_table("tasks")
    op.drop_table("messages")
    op.drop_table("psychological_profiles")
    op.drop_index("ix_users_telegram_id", table_name="users")
    op.drop_table("users")
