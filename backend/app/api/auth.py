from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_student
from app.core.config import Settings, get_settings
from app.core.security import create_access_token, hash_password
from app.db.models import Student
from app.db.session import get_db
from app.schemas.auth import (
    AuthResponse,
    OnboardingUpdateRequest,
    StudentLoginRequest,
    StudentProfile,
    StudentRegisterRequest,
)
from app.services.auth_service import (
    login_student,
    register_student,
    to_student_profile,
    update_onboarding,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def _set_auth_cookie(response: Response, token: str, settings: Settings) -> None:
    response.set_cookie(
        key=settings.cookie_name,
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60,
        path="/",
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: StudentRegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    auth_res = await register_student(db, payload, settings)
    _set_auth_cookie(response, auth_res.access_token, settings)
    return auth_res


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: StudentLoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    auth_res = await login_student(db, payload, settings)
    _set_auth_cookie(response, auth_res.access_token, settings)
    return auth_res


@router.post("/demo", response_model=AuthResponse)
async def demo_student_session(
    response: Response,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AuthResponse:
    """Provide a real persisted demo student account in PostgreSQL for quick hackathon evaluation."""
    res = await db.execute(select(Student).where(Student.username == "aarav_demo"))
    student = res.scalar_one_or_none()
    if student is None:
        student = Student(
            username="aarav_demo",
            display_name="Aarav Sharma",
            password_hash=hash_password("demo_student_pass_2026"),
            class_level=7,
            preferred_language="hinglish",
            subjects=["Science", "Mathematics", "Social Science", "English"],
            onboarding_completed=True,
        )
        db.add(student)
        await db.commit()
        await db.refresh(student)

    token = create_access_token(student.id, settings)
    _set_auth_cookie(response, token, settings)
    return AuthResponse(student=to_student_profile(student), access_token=token)


@router.post("/logout")
async def logout(response: Response, settings: Settings = Depends(get_settings)) -> dict:
    response.delete_cookie(key=settings.cookie_name, path="/")
    return {"status": "logged_out"}


@router.get("/me", response_model=StudentProfile)
async def me(student: Student = Depends(get_current_student)) -> StudentProfile:
    return to_student_profile(student)


@router.put("/onboarding", response_model=StudentProfile)
async def onboarding(
    payload: OnboardingUpdateRequest,
    student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
) -> StudentProfile:
    return await update_onboarding(db, student, payload)
