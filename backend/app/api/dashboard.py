from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_student
from app.db.models import Student
from app.db.session import get_db
from app.schemas.dashboard import CurriculumTopicItem, DashboardSummaryResponse
from app.services.history_service import get_dashboard_summary, list_curriculum_topics

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
async def dashboard_summary(
    student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
) -> DashboardSummaryResponse:
    return await get_dashboard_summary(db, student)


@router.get("/curriculum", response_model=List[CurriculumTopicItem])
async def curriculum_catalog() -> List[CurriculumTopicItem]:
    return list_curriculum_topics()
