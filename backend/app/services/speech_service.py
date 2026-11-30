from __future__ import annotations

from typing import Optional

from app.core.config import Settings
from app.providers.stt_provider import ALLOWED_AUDIO_MIME_PREFIXES, transcribe_audio
from app.providers.tts_provider import synthesize_audio
from app.schemas.voice import LanguageCode, SynthesizeRequest, SynthesizeResponse, TranscriptionResponse

__all__ = [
    "ALLOWED_AUDIO_MIME_PREFIXES",
    "transcribe_audio_bytes",
    "synthesize_speech",
]


async def transcribe_audio_bytes(
    audio_bytes: bytes,
    filename: str,
    content_type: str,
    settings: Settings,
    language_hint: Optional[LanguageCode] = None,
) -> TranscriptionResponse:
    """Delegate STT to configured provider abstraction (OpenAI / Gemini / faster-whisper / fallback)."""
    return await transcribe_audio(
        audio_bytes=audio_bytes,
        filename=filename,
        content_type=content_type,
        settings=settings,
        language_hint=language_hint,
    )


async def synthesize_speech(
    payload: SynthesizeRequest,
    settings: Settings,
) -> SynthesizeResponse:
    """Delegate TTS to configured neural provider abstraction with natural conversational pacing."""
    return await synthesize_audio(payload, settings)
