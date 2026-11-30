from __future__ import annotations

from typing import Optional

from fastapi import Cookie, Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.core.exceptions import AuthenticationError
from app.core.security import decode_access_token, get_client_ip, rate_limiter
from app.db.models import Student
from app.db.session import get_db
from app.services.auth_service import get_student_by_id


async def get_current_student(
    request: Request,
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    authorization: Optional[str] = Header(default=None),
    session_cookie: Optional[str] = Cookie(default=None, alias="shiksha_session"),
) -> Student:
    token: Optional[str] = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
    elif session_cookie:
        token = session_cookie.strip()

    if not token:
        raise AuthenticationError("Please sign in to access your Shiksha AI classroom.")

    student_id = decode_access_token(token, settings)
    student = await get_student_by_id(db, student_id)
    if student is None:
        raise AuthenticationError("Student account not found.")
    return student


async def enforce_ai_rate_limit(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> None:
    ip = get_client_ip(dict(request.headers), request.client.host if request.client else None)
    rate_limiter.check(f"ai:{ip}", limit=settings.ai_rate_limit_per_minute, window_seconds=60)
