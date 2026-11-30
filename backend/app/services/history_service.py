from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.curriculum.ncert_catalog import TOPICS
from app.db.models import LearningSession, QuizAttempt, Student, TopicProgress
from app.schemas.dashboard import (
    CurriculumTopicItem,
    DashboardSummaryResponse,
    RecentLessonOut,
    RecentQuizOut,
    RecommendedLessonOut,
    TopicProgressOut,
)


async def record_topic_study(
    db: AsyncSession,
    student_id: str,
    subject: str,
    topic_slug: str,
    topic_title: str,
    class_level: int,
    understanding_score: Optional[float] = None,
) -> TopicProgress:
    res = await db.execute(
        select(TopicProgress).where(
            TopicProgress.student_id == student_id,
            TopicProgress.topic_slug == topic_slug,
        )
    )
    progress = res.scalar_one_or_none()
    now = datetime.now(timezone.utc)

    if progress is None:
        base_mastery = round((understanding_score * 100.0) if understanding_score is not None else 35.0, 1)
        progress = TopicProgress(
            student_id=student_id,
            subject=subject,
            topic_slug=topic_slug,
            topic_title=topic_title,
            class_level=class_level,
            mastery_score=base_mastery,
            sessions_count=1,
            quizzes_count=0,
            last_studied_at=now,
        )
        db.add(progress)
    else:
        if understanding_score is None:
            progress.sessions_count += 1
            progress.mastery_score = round(min(100.0, max(progress.mastery_score, 35.0) + 5.0), 1)
        else:
            eval_pct = understanding_score * 100.0
            progress.mastery_score = round((progress.mastery_score * 0.5) + (eval_pct * 0.5), 1)
        progress.last_studied_at = now

    await db.flush()
    return progress


async def record_quiz_result(
    db: AsyncSession,
    student_id: str,
    subject: str,
    topic_slug: str,
    topic_title: str,
    class_level: int,
    quiz_percentage: float,
) -> TopicProgress:
    res = await db.execute(
        select(TopicProgress).where(
            TopicProgress.student_id == student_id,
            TopicProgress.topic_slug == topic_slug,
        )
    )
    progress = res.scalar_one_or_none()
    now = datetime.now(timezone.utc)

    if progress is None:
        progress = TopicProgress(
            student_id=student_id,
            subject=subject,
            topic_slug=topic_slug,
            topic_title=topic_title,
            class_level=class_level,
            mastery_score=round(quiz_percentage, 1),
            sessions_count=0,
            quizzes_count=1,
            last_quiz_percentage=quiz_percentage,
            last_studied_at=now,
        )
        db.add(progress)
    else:
        progress.quizzes_count += 1
        progress.last_quiz_percentage = quiz_percentage
        progress.mastery_score = round((progress.mastery_score * 0.4) + (quiz_percentage * 0.6), 1)
        progress.last_studied_at = now

    await db.flush()
    return progress


async def get_dashboard_summary(db: AsyncSession, student: Student) -> DashboardSummaryResponse:
    sessions_res = await db.execute(
        select(LearningSession)
        .where(LearningSession.student_id == student.id)
        .order_by(desc(LearningSession.created_at))
        .limit(10)
    )
    sessions = list(sessions_res.scalars().all())

    quizzes_res = await db.execute(
        select(QuizAttempt)
        .where(QuizAttempt.student_id == student.id)
        .order_by(desc(QuizAttempt.created_at))
        .limit(10)
    )
    quizzes = list(quizzes_res.scalars().all())

    progress_res = await db.execute(
        select(TopicProgress)
        .where(TopicProgress.student_id == student.id)
        .order_by(desc(TopicProgress.last_studied_at))
    )
    progress_rows = list(progress_res.scalars().all())

    topic_progress_out = [
        TopicProgressOut(
            subject=p.subject,
            topic_slug=p.topic_slug,
            topic_title=p.topic_title,
            class_level=p.class_level,
            mastery_score=p.mastery_score,
            sessions_count=p.sessions_count,
            quizzes_count=p.quizzes_count,
            last_quiz_percentage=p.last_quiz_percentage,
            last_studied_at=p.last_studied_at,
        )
        for p in progress_rows
    ]

    strong_topics = [p for p in topic_progress_out if p.mastery_score >= 70.0]
    weak_topics = [p for p in topic_progress_out if p.mastery_score < 70.0]

    avg_quiz = round(sum(q.percentage for q in quizzes) / len(quizzes), 1) if quizzes else 0.0
    overall_mastery = (
        round(sum(p.mastery_score for p in progress_rows) / len(progress_rows), 1)
        if progress_rows
        else 0.0
    )

    studied_slugs = {p.topic_slug for p in progress_rows}
    recommended: List[RecommendedLessonOut] = []

    # First recommend weak topics for revision
    for w in weak_topics[:2]:
        topic = next((t for t in TOPICS if t.slug == w.topic_slug), None)
        if topic:
            recommended.append(
                RecommendedLessonOut(
                    subject=topic.subject,
                    topic_slug=topic.slug,
                    topic_title=topic.title,
                    class_level=topic.class_level,
                    visual_component=topic.visual_component,
                    reason=f"Boost mastery from {w.mastery_score}% with an animated recap",
                    sample_question=topic.sample_questions[0],
                )
            )

    # Next recommend unstudied NCERT topics matching student's subjects
    for topic in TOPICS:
        if len(recommended) >= 4:
            break
        if topic.slug in studied_slugs:
            continue
        recommended.append(
            RecommendedLessonOut(
                subject=topic.subject,
                topic_slug=topic.slug,
                topic_title=topic.title,
                class_level=topic.class_level,
                visual_component=topic.visual_component,
                reason=f"Recommended NCERT Class {topic.class_level} {topic.subject} lesson",
                sample_question=topic.sample_questions[0],
            )
        )

    return DashboardSummaryResponse(
        student_name=student.display_name,
        class_level=student.class_level,
        preferred_language=student.preferred_language,
        subjects=list(student.subjects or ["Science", "Mathematics", "Social Science", "English"]),
        total_lessons=len(sessions),
        total_quizzes=len(quizzes),
        average_quiz_score=avg_quiz,
        overall_mastery=overall_mastery,
        recent_lessons=[
            RecentLessonOut(
                session_id=s.id,
                subject=s.subject,
                topic_slug=s.topic_slug,
                topic_title=s.topic_title,
                class_level=s.class_level,
                language=s.language,
                visual_component=s.visual_component,
                understanding_score=s.understanding_score,
                created_at=s.created_at,
            )
            for s in sessions
        ],
        recent_quizzes=[
            RecentQuizOut(
                attempt_id=q.id,
                subject=q.subject,
                topic_slug=q.topic_slug,
                topic_title=q.topic_title,
                score=q.score,
                total_questions=q.total_questions,
                percentage=q.percentage,
                created_at=q.created_at,
            )
            for q in quizzes
        ],
        topic_progress=topic_progress_out,
        strong_topics=strong_topics,
        weak_topics=weak_topics,
        recommended_lessons=recommended,
    )


def list_curriculum_topics() -> List[CurriculumTopicItem]:
    return [
        CurriculumTopicItem(
            topic_slug=t.slug,
            topic_title=t.title,
            subject=t.subject,
            class_level=t.class_level,
            visual_component=t.visual_component,
            sample_questions=list(t.sample_questions),
        )
        for t in TOPICS
    ]
