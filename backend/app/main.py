from __future__ import annotations

import logging
import uuid
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import auth, dashboard, health, quiz, teach, video, voice
from app.core.config import get_settings
from app.core.exceptions import (
    RateLimitError,
    ShikshaError,
    shiksha_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.core.logging import configure_logging
from app.core.security import get_client_ip, rate_limiter
from app.db.base import Base
from app.db.session import dispose_engine, get_engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    settings = get_settings()
    configure_logging(settings.log_level)
    logger.info("Starting Shiksha AI backend (%s)", settings.app_env)
    if settings.database_url.startswith("sqlite"):
        from app.db import models as _models  # noqa: F401

        engine = get_engine()
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    yield
    await dispose_engine()
    logger.info("Shutting down Shiksha AI backend")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="Voice-first multilingual AI educational platform for Indian Classes 6-8.",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def request_context_and_rate_limit(request: Request, call_next):
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        request.state.request_id = request_id

        if request.method != "OPTIONS" and not request.url.path.startswith("/health"):
            ip = get_client_ip(dict(request.headers), request.client.host if request.client else None)
            try:
                rate_limiter.check(f"global:{ip}", limit=settings.rate_limit_requests_per_minute, window_seconds=60)
            except RateLimitError as exc:
                return JSONResponse(
                    status_code=exc.status_code,
                    content={"error": {"code": exc.code, "message": exc.message}, "request_id": request_id},
                    headers={"X-Request-ID": request_id},
                )

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )

    app.add_exception_handler(ShikshaError, shiksha_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_exception_handler)

    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(teach.router)
    app.include_router(voice.router)
    app.include_router(quiz.router)
    app.include_router(dashboard.router)
    app.include_router(video.router)

    return app


app = create_app()
