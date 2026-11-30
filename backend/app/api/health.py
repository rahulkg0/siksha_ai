from __future__ import annotations

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.providers.llm_provider import pick_llm_provider
from app.services.video_renderer_service import is_video_renderer_available

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def health_live() -> dict:
    return {"status": "alive", "service": "shiksha-ai-backend"}


@router.get("/health/ready")
@router.get("/health")
async def health_ready(
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> JSONResponse:
    db_ok = False
    try:
        await db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    llm_provider = pick_llm_provider(settings)
    ai_configured = llm_provider != "local"
    tts_pref = settings.tts_provider.lower().strip()
    neural_tts_configured = (
        tts_pref != "browser"
        and bool(settings.elevenlabs_api_key or settings.sarvam_api_key or settings.openai_api_key)
    )
    resolved_tts = (
        "browser"
        if tts_pref == "browser"
        else (
            "elevenlabs"
            if (tts_pref == "elevenlabs" or (tts_pref == "auto" and settings.elevenlabs_api_key))
            else (
                "sarvam"
                if (tts_pref == "sarvam" or (tts_pref == "auto" and settings.sarvam_api_key))
                else (
                    "openai"
                    if (tts_pref == "openai" or (tts_pref == "auto" and settings.openai_api_key))
                    else "browser"
                )
            )
        )
    )

    payload = {
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
        "ai_provider_configured": ai_configured,
        "demo_mode": not ai_configured,
        "llm_provider": llm_provider,
        "tts_provider": resolved_tts,
        "neural_tts_configured": neural_tts_configured,
        "video_renderer_available": is_video_renderer_available(settings),
    }
    return JSONResponse(
        status_code=status.HTTP_200_OK if db_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
        content=payload,
    )
