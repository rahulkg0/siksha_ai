from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import LearningSession, LessonMessage, Student, TopicProgress


@dataclass
class LearnerContext:
    student_id: str
    display_name: str
    class_level: int
    preferred_language: str
    strong_topics: List[str]
    weak_topics: List[str]
    recent_turns: List[str]
    prior_attempts_on_session: int
    last_topic_title: Optional[str]


async def load_learner_context(
    db: AsyncSession,
    student: Student,
    session_id: Optional[str] = None,
) -> LearnerContext:
    """Gather learner history, strengths/weaknesses, and current session context for adaptive teaching."""
    progress_res = await db.execute(
        select(TopicProgress)
        .where(TopicProgress.student_id == student.id)
        .order_by(desc(TopicProgress.last_studied_at))
        .limit(12)
    )
    progress_rows = list(progress_res.scalars().all())
    strong = [p.topic_title for p in progress_rows if p.mastery_score >= 70.0][:4]
    weak = [p.topic_title for p in progress_rows if p.mastery_score < 60.0][:4]

    recent_turns: List[str] = []
    prior_attempts = 0
    last_topic_title: Optional[str] = None

    if session_id:
        sess_res = await db.execute(
            select(LearningSession).where(
                LearningSession.id == session_id,
                LearningSession.student_id == student.id,
            )
        )
        sess_obj = sess_res.scalar_one_or_none()
        if sess_obj is not None:
            last_topic_title = sess_obj.topic_title
            msg_res = await db.execute(
                select(LessonMessage)
                .where(LessonMessage.session_id == sess_obj.id)
                .order_by(desc(LessonMessage.created_at))
                .limit(6)
            )
            msgs = list(reversed(msg_res.scalars().all()))
            for m in msgs:
                recent_turns.append(f"{m.role}: {m.content[:180]}")
                if m.role == "teacher":
                    prior_attempts += 1

    return LearnerContext(
        student_id=student.id,
        display_name=student.display_name,
        class_level=student.class_level,
        preferred_language=student.preferred_language,
        strong_topics=strong,
        weak_topics=weak,
        recent_turns=recent_turns,
        prior_attempts_on_session=prior_attempts,
        last_topic_title=last_topic_title,
    )
