from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

LanguageCode = Literal["en", "hi", "hinglish"]
SubjectName = Literal["Mathematics", "Science", "Social Science", "English"]


class StudentRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=40, pattern=r"^[a-zA-Z0-9_.-]+$")
    display_name: str = Field(..., min_length=2, max_length=80)
    password: str = Field(..., min_length=6, max_length=100)
    class_level: Literal[6, 7, 8] = 7
    preferred_language: LanguageCode = "hinglish"
    subjects: List[SubjectName] = Field(
        default_factory=lambda: ["Science", "Mathematics", "Social Science", "English"]
    )


class StudentLoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=40)
    password: str = Field(..., min_length=1, max_length=100)


class OnboardingUpdateRequest(BaseModel):
    display_name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    class_level: Literal[6, 7, 8]
    preferred_language: LanguageCode
    subjects: List[SubjectName] = Field(..., min_length=1, max_length=4)


class StudentProfile(BaseModel):
    id: str
    username: str
    display_name: str
    class_level: int
    preferred_language: LanguageCode
    subjects: List[str]
    onboarding_completed: bool
    created_at: datetime


class AuthResponse(BaseModel):
    student: StudentProfile
    access_token: str
    token_type: str = "bearer"
