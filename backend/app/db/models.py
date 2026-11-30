from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_id() -> str:
    return str(uuid.uuid4())


class Student(Base):
    __tablename__ = "students"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    class_level: Mapped[int] = mapped_column(Integer, nullable=False, default=7)
    preferred_language: Mapped[str] = mapped_column(String(16), nullable=False, default="hinglish")
    subjects: Mapped[List[str]] = mapped_column(JSON, nullable=False, default=list)
    onboarding_completed: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    sessions: Mapped[List["LearningSession"]] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )
    quiz_attempts: Mapped[List["QuizAttempt"]] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )
    topic_progress: Mapped[List["TopicProgress"]] = relationship(
        back_populates="student", cascade="all, delete-orphan"
    )


class LearningSession(Base):
    __tablename__ = "learning_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True
    )
    subject: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    topic_slug: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    topic_title: Mapped[str] = mapped_column(String(200), nullable=False)
    class_level: Mapped[int] = mapped_column(Integer, nullable=False, default=7)
    language: Mapped[str] = mapped_column(String(16), nullable=False, default="hinglish")
    visual_component: Mapped[str] = mapped_column(String(80), nullable=False, default="photosynthesis")
    understanding_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    student: Mapped["Student"] = relationship(back_populates="sessions")
    messages: Mapped[List["LessonMessage"]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="LessonMessage.created_at"
    )


class LessonMessage(Base):
    __tablename__ = "lesson_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("learning_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    role: Mapped[str] = mapped_column(String(24), nullable=False)  # student | teacher | evaluation
    content: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(16), nullable=False, default="hinglish")
    visual_plan: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    session: Mapped["LearningSession"] = relationship(back_populates="messages")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True
    )
    subject: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    topic_slug: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    topic_title: Mapped[str] = mapped_column(String(200), nullable=False)
    class_level: Mapped[int] = mapped_column(Integer, nullable=False, default=7)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    percentage: Mapped[float] = mapped_column(Float, nullable=False)
    answers_detail: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    student: Mapped["Student"] = relationship(back_populates="quiz_attempts")


class TopicProgress(Base):
    __tablename__ = "topic_progress"
    __table_args__ = (
        UniqueConstraint("student_id", "topic_slug", name="uq_student_topic_slug"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True
    )
    subject: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    topic_slug: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    topic_title: Mapped[str] = mapped_column(String(200), nullable=False)
    class_level: Mapped[int] = mapped_column(Integer, nullable=False, default=7)
    mastery_score: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)  # 0 to 100
    sessions_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    quizzes_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_quiz_percentage: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    last_studied_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    student: Mapped["Student"] = relationship(back_populates="topic_progress")
