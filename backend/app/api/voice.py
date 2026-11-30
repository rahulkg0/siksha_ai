from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.deps import enforce_ai_rate_limit, get_current_student
from app.core.config import Settings, get_settings
from app.db.models import Student
from app.schemas.voice import (
    DetectLanguageRequest,
    DetectLanguageResponse,
    LanguageCode,
    SynthesizeRequest,
    SynthesizeResponse,
    TranscriptionResponse,
)
from app.services.language_service import detect_language
from app.services.speech_service import synthesize_speech, transcribe_audio_bytes

router = APIRouter(prefix="/api/v1/voice", tags=["voice"])


@router.post("/detect-language", response_model=DetectLanguageResponse)
async def detect_lang(
    payload: DetectLanguageRequest,
    _student: Student = Depends(get_current_student),
) -> DetectLanguageResponse:
    return detect_language(payload.text)


@router.post("/transcribe", response_model=TranscriptionResponse, dependencies=[Depends(enforce_ai_rate_limit)])
async def transcribe(
    audio: UploadFile = File(...),
    language_hint: Optional[LanguageCode] = Form(default=None),
    _student: Student = Depends(get_current_student),
    settings: Settings = Depends(get_settings),
) -> TranscriptionResponse:
    # Read strictly in memory; raw student audio is never persisted on disk
    audio_bytes = await audio.read(settings.max_audio_upload_bytes + 1)
    return await transcribe_audio_bytes(
        audio_bytes=audio_bytes,
        filename=audio.filename or "recording.webm",
        content_type=audio.content_type or "audio/webm",
        settings=settings,
        language_hint=language_hint,
    )


@router.post("/synthesize", response_model=SynthesizeResponse, dependencies=[Depends(enforce_ai_rate_limit)])
async def synthesize(
    payload: SynthesizeRequest,
    _student: Student = Depends(get_current_student),
    settings: Settings = Depends(get_settings),
) -> SynthesizeResponse:
    return await synthesize_speech(payload, settings)
