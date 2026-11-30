from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class TopicProgressOut(BaseModel):
    subject: str
    topic_slug: str
    topic_title: str
    class_level: int
    mastery_score: float
    sessions_count: int
    quizzes_count: int
    last_quiz_percentage: Optional[float] = None
    last_studied_at: datetime


class RecentLessonOut(BaseModel):
    session_id: str
    subject: str
    topic_slug: str
    topic_title: str
    class_level: int
    language: str
    visual_component: str
    understanding_score: Optional[float] = None
    created_at: datetime


class RecentQuizOut(BaseModel):
    attempt_id: str
    subject: str
    topic_slug: str
    topic_title: str
    score: int
    total_questions: int
    percentage: float
    created_at: datetime


class RecommendedLessonOut(BaseModel):
    subject: str
    topic_slug: str
    topic_title: str
    class_level: int
    visual_component: str
    reason: str
    sample_question: str


class DashboardSummaryResponse(BaseModel):
    student_name: str
    class_level: int
    preferred_language: str
    subjects: List[str]
    total_lessons: int
    total_quizzes: int
    average_quiz_score: float
    overall_mastery: float
    recent_lessons: List[RecentLessonOut]
    recent_quizzes: List[RecentQuizOut]
    topic_progress: List[TopicProgressOut]
    strong_topics: List[TopicProgressOut]
    weak_topics: List[TopicProgressOut]
    recommended_lessons: List[RecommendedLessonOut]


class CurriculumTopicItem(BaseModel):
    topic_slug: str
    topic_title: str
    subject: str
    class_level: int
    visual_component: str
    sample_questions: List[str]
