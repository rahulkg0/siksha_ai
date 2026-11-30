from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import AuthenticationError, ShikshaError
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import Student
from app.schemas.auth import (
    AuthResponse,
    OnboardingUpdateRequest,
    StudentLoginRequest,
    StudentProfile,
    StudentRegisterRequest,
)


def to_student_profile(student: Student) -> StudentProfile:
    return StudentProfile(
        id=student.id,
        username=student.username,
        display_name=student.display_name,
        class_level=student.class_level,
        preferred_language=student.preferred_language,  # type: ignore[arg-type]
        subjects=list(student.subjects or ["Science", "Mathematics", "Social Science", "English"]),
        onboarding_completed=student.onboarding_completed,
        created_at=student.created_at,
    )


async def register_student(
    db: AsyncSession,
    payload: StudentRegisterRequest,
    settings: Settings,
) -> AuthResponse:
    username = payload.username.lower().strip()
    existing = await db.execute(select(Student).where(Student.username == username))
    if existing.scalar_one_or_none() is not None:
        raise ShikshaError(
            message="This username is already taken. Try logging in or choose another username.",
            code="USERNAME_EXISTS",
            status_code=409,
        )

    student = Student(
        username=username,
        display_name=payload.display_name.strip(),
        password_hash=hash_password(payload.password),
        class_level=payload.class_level,
        preferred_language=payload.preferred_language,
        subjects=list(payload.subjects),
        onboarding_completed=True,
    )
    db.add(student)
    await db.commit()
    await db.refresh(student)

    token = create_access_token(student.id, settings)
    return AuthResponse(student=to_student_profile(student), access_token=token)


async def login_student(
    db: AsyncSession,
    payload: StudentLoginRequest,
    settings: Settings,
) -> AuthResponse:
    username = payload.username.lower().strip()
    result = await db.execute(select(Student).where(Student.username == username))
    student = result.scalar_one_or_none()
    if student is None or not verify_password(payload.password, student.password_hash):
        raise AuthenticationError("Invalid username or password.")

    token = create_access_token(student.id, settings)
    return AuthResponse(student=to_student_profile(student), access_token=token)


async def get_student_by_id(db: AsyncSession, student_id: str) -> Optional[Student]:
    result = await db.execute(select(Student).where(Student.id == student_id))
    return result.scalar_one_or_none()


async def update_onboarding(
    db: AsyncSession,
    student: Student,
    payload: OnboardingUpdateRequest,
) -> StudentProfile:
    if payload.display_name:
        student.display_name = payload.display_name.strip()
    student.class_level = payload.class_level
    student.preferred_language = payload.preferred_language
    student.subjects = list(payload.subjects)
    student.onboarding_completed = True
    await db.commit()
    await db.refresh(student)
    return to_student_profile(student)
