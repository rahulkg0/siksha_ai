from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_student
from app.db.models import Student
from app.db.session import get_db
from app.schemas.quiz import (
    QuizGenerateRequest,
    QuizGenerateResponse,
    QuizSubmitRequest,
    QuizSubmitResponse,
)
from app.services.quiz_service import generate_quiz, submit_quiz

router = APIRouter(prefix="/api/v1/quiz", tags=["quiz"])


@router.post("/generate", response_model=QuizGenerateResponse)
async def create_quiz(
    payload: QuizGenerateRequest,
    _student: Student = Depends(get_current_student),
) -> QuizGenerateResponse:
    return generate_quiz(payload)


@router.post("/submit", response_model=QuizSubmitResponse)
async def grade_quiz(
    payload: QuizSubmitRequest,
    student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
) -> QuizSubmitResponse:
    return await submit_quiz(db, student, payload)
