from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

LanguageCode = Literal["en", "hi", "hinglish"]


class QuizGenerateRequest(BaseModel):
    subject: str = Field(..., min_length=2, max_length=64)
    topic_slug: Optional[str] = Field(default=None, max_length=120)
    class_level: Literal[6, 7, 8] = 7
    language: LanguageCode = "hinglish"
    num_questions: int = Field(default=4, ge=1, le=8)


class QuizQuestionPublic(BaseModel):
    id: str
    prompt: str
    options: List[str]
    hint: str
    concept_tag: str


class QuizGenerateResponse(BaseModel):
    quiz_id: str
    subject: str
    topic_slug: str
    topic_title: str
    class_level: int
    language: LanguageCode
    questions: List[QuizQuestionPublic]


class QuizSubmitRequest(BaseModel):
    subject: str = Field(..., min_length=2, max_length=64)
    topic_slug: str = Field(..., min_length=2, max_length=120)
    topic_title: str = Field(..., min_length=2, max_length=200)
    class_level: Literal[6, 7, 8] = 7
    language: LanguageCode = "hinglish"
    answers: Dict[str, int]  # question_id -> selected option index


class QuizQuestionReview(BaseModel):
    question_id: str
    prompt: str
    selected_index: int
    correct_index: int
    is_correct: bool
    explanation: str
    concept_tag: str


class QuizSubmitResponse(BaseModel):
    attempt_id: str
    score: int
    total_questions: int
    percentage: float
    feedback_summary: str
    mastery_score: float
    review: List[QuizQuestionReview]
    created_at: datetime
