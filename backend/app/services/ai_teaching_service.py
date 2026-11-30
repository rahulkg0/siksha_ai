from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.db.models import Student
from app.schemas.teaching import AskRequest, FollowUpRequest, TeachingResponse
from app.services.teaching_engine_service import orchestrate_ask, orchestrate_followup


async def ask_teacher(
    db: AsyncSession,
    student: Student,
    payload: AskRequest,
    settings: Settings,
) -> TeachingResponse:
    return await orchestrate_ask(db, student, payload, settings)


async def handle_followup(
    db: AsyncSession,
    student: Student,
    payload: FollowUpRequest,
    settings: Settings,
) -> TeachingResponse:
    return await orchestrate_followup(db, student, payload, settings)
