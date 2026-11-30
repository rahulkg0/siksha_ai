"""Initial Shiksha AI PostgreSQL schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-11-29 18:20:00.000000
"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "students",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column("password_hash", sa.String(length=256), nullable=False),
        sa.Column("class_level", sa.Integer(), nullable=False, server_default="7"),
        sa.Column("preferred_language", sa.String(length=16), nullable=False, server_default="hinglish"),
        sa.Column("subjects", sa.JSON(), nullable=False),
        sa.Column("onboarding_completed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_students_username", "students", ["username"], unique=True)

    op.create_table(
        "learning_sessions",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("student_id", sa.String(length=36), sa.ForeignKey("students.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subject", sa.String(length=64), nullable=False),
        sa.Column("topic_slug", sa.String(length=120), nullable=False),
        sa.Column("topic_title", sa.String(length=200), nullable=False),
        sa.Column("class_level", sa.Integer(), nullable=False, server_default="7"),
        sa.Column("language", sa.String(length=16), nullable=False, server_default="hinglish"),
        sa.Column("visual_component", sa.String(length=80), nullable=False, server_default="photosynthesis"),
        sa.Column("understanding_score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_learning_sessions_student_id", "learning_sessions", ["student_id"])
    op.create_index("ix_learning_sessions_subject", "learning_sessions", ["subject"])
    op.create_index("ix_learning_sessions_topic_slug", "learning_sessions", ["topic_slug"])
    op.create_index("ix_learning_sessions_created_at", "learning_sessions", ["created_at"])

    op.create_table(
        "lesson_messages",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("session_id", sa.String(length=36), sa.ForeignKey("learning_sessions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(length=24), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("language", sa.String(length=16), nullable=False, server_default="hinglish"),
        sa.Column("visual_plan", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_lesson_messages_session_id", "lesson_messages", ["session_id"])

    op.create_table(
        "quiz_attempts",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("student_id", sa.String(length=36), sa.ForeignKey("students.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subject", sa.String(length=64), nullable=False),
        sa.Column("topic_slug", sa.String(length=120), nullable=False),
        sa.Column("topic_title", sa.String(length=200), nullable=False),
        sa.Column("class_level", sa.Integer(), nullable=False, server_default="7"),
        sa.Column("score", sa.Integer(), nullable=False),
        sa.Column("total_questions", sa.Integer(), nullable=False),
        sa.Column("percentage", sa.Float(), nullable=False),
        sa.Column("answers_detail", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_quiz_attempts_student_id", "quiz_attempts", ["student_id"])
    op.create_index("ix_quiz_attempts_subject", "quiz_attempts", ["subject"])
    op.create_index("ix_quiz_attempts_topic_slug", "quiz_attempts", ["topic_slug"])
    op.create_index("ix_quiz_attempts_created_at", "quiz_attempts", ["created_at"])

    op.create_table(
        "topic_progress",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("student_id", sa.String(length=36), sa.ForeignKey("students.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subject", sa.String(length=64), nullable=False),
        sa.Column("topic_slug", sa.String(length=120), nullable=False),
        sa.Column("topic_title", sa.String(length=200), nullable=False),
        sa.Column("class_level", sa.Integer(), nullable=False, server_default="7"),
        sa.Column("mastery_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("sessions_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("quizzes_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_quiz_percentage", sa.Float(), nullable=True),
        sa.Column("last_studied_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("student_id", "topic_slug", name="uq_student_topic_slug"),
    )
    op.create_index("ix_topic_progress_student_id", "topic_progress", ["student_id"])
    op.create_index("ix_topic_progress_subject", "topic_progress", ["subject"])
    op.create_index("ix_topic_progress_topic_slug", "topic_progress", ["topic_slug"])


def downgrade() -> None:
    op.drop_table("topic_progress")
    op.drop_table("quiz_attempts")
    op.drop_table("lesson_messages")
    op.drop_table("learning_sessions")
    op.drop_table("students")
