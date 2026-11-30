from __future__ import annotations

import asyncio
import base64
import io
import logging
import math
import re
import time
from typing import Any, Optional, Tuple

import httpx

from app.core.config import Settings
from app.core.exceptions import ShikshaError
from app.schemas.voice import LanguageCode, TranscriptionResponse
from app.services.language_service import detect_language, language_to_bcp47

logger = logging.getLogger(__name__)

_LOCAL_WHISPER_MODEL: Any = None

# Reject unexpected non-Indian/non-English scripts (Greek, Cyrillic, CJK, Arabic, Hangul, etc.)
DISALLOWED_SCRIPT_RE = re.compile(
    r"[\u0370-\u03FF\u0400-\u04FF\u0590-\u05FF\u0600-\u06FF\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]"
)
VALID_SPEECH_CHAR_RE = re.compile(r"[A-Za-z0-9\u0900-\u097F]")

ALLOWED_AUDIO_MIME_PREFIXES = (
    "audio/webm",
    "audio/wav",
    "audio/wave",
    "audio/x-wav",
    "audio/ogg",
    "audio/mpeg",
    "audio/mp3",
    "audio/mp4",
    "audio/aac",
    "audio/x-m4a",
    "video/mp4",
    "video/webm",
    "application/octet-stream",
)

HINDI_HINGLISH_HOTWORDS = (
    "photosynthesis water cycle fractions equivalent solar system electric circuit gravity rainbow "
    "lever mass weight human heart blood circulation algebra equation triangle graph moon phases "
    "kya hota hai kaise batao samjhao paudhe paani bijli suraj chand"
)

LOW_CONFIDENCE_MSG = "I couldn't understand that clearly. Please speak again."


def validate_transcript_reliability(
    transcript: str,
    confidence: float,
    stt_lang_code: Optional[str] = None,
) -> Tuple[bool, Optional[str]]:
    """Reject empty, non-Hindi/non-English scripts, or low-confidence noisy transcriptions."""
    cleaned = transcript.strip()
    if len(VALID_SPEECH_CHAR_RE.findall(cleaned)) < 2:
        return False, LOW_CONFIDENCE_MSG
    if DISALLOWED_SCRIPT_RE.search(cleaned):
        return False, "Unsupported script detected. Please speak in Hindi, English, or Hinglish."
    if stt_lang_code and stt_lang_code not in ("en", "hi", "en-IN", "hi-IN"):
        return False, LOW_CONFIDENCE_MSG
    if confidence < 0.35:
        return False, LOW_CONFIDENCE_MSG
    return True, None


def _get_local_whisper_model(model_name: str) -> Any:
    global _LOCAL_WHISPER_MODEL
    if _LOCAL_WHISPER_MODEL is None:
        from faster_whisper import WhisperModel  # type: ignore[import-not-found]

        _LOCAL_WHISPER_MODEL = WhisperModel(model_name, device="cpu", compute_type="int8")
    return _LOCAL_WHISPER_MODEL


def _run_local_whisper(
    audio_bytes: bytes,
    model_name: str,
    language_hint: Optional[LanguageCode],
) -> Tuple[str, float, str]:
    model = _get_local_whisper_model(model_name)

    # Lock strictly to 'hi' (Devanagari Hindi) or 'en' (English/Romanized Hinglish).
    lang_arg = "hi" if language_hint == "hi" else "en"
    initial_prompt = (
        "कक्षा 6-8 विज्ञान और गणित: प्रकाश संश्लेषण, जल चक्र, भिन्न, हृदय, गुरुत्वाकर्षण, इंद्रधनुष क्या होता है बताओ।"
        if lang_arg == "hi"
        else "Indian student asking in English or Hinglish: Photosynthesis kya hota hai batao, how does the human heart work, explain fractions, why does the moon change shape, samjhao."
    )

    def _decode(lang_code: str, prompt: str) -> Tuple[str, float, str]:
        stream = io.BytesIO(audio_bytes)
        seg_iter, info = model.transcribe(
            stream,
            language=lang_code,
            initial_prompt=prompt,
            hotwords=HINDI_HINGLISH_HOTWORDS,
            vad_filter=True,
            beam_size=5,
        )
        segs = list(seg_iter)
        text = " ".join(s.text.strip() for s in segs if s.text).strip()
        if not segs or not text:
            return "", 0.0, str(getattr(info, "language", lang_code))

        avg_lp = sum(float(getattr(s, "avg_logprob", -0.8)) for s in segs) / len(segs)
        avg_ns = sum(float(getattr(s, "no_speech_prob", 0.1)) for s in segs) / len(segs)
        raw_conf = math.exp(max(-3.0, min(0.0, avg_lp))) * max(0.0, 1.0 - 0.65 * avg_ns)
        conf = round(max(0.0, min(1.0, raw_conf)), 2)
        if avg_ns > 0.72:
            conf = min(conf, 0.25)
        return text, conf, str(getattr(info, "language", lang_code))

    transcript, conf, det_lang = _decode(lang_arg, initial_prompt)
    if transcript and DISALLOWED_SCRIPT_RE.search(transcript):
        # Safety retry locked to English/Roman script if any disallowed script appeared
        transcript, conf, det_lang = _decode("en", initial_prompt)

    return transcript, conf, det_lang


async def _try_elevenlabs_stt(
    audio_bytes: bytes,
    filename: str,
    normalized_ct: str,
    settings: Settings,
    language_hint: Optional[LanguageCode],
) -> Optional[TranscriptionResponse]:
    """Attempt ElevenLabs Scribe STT. Returns None if ElevenLabs key is absent or the call fails."""
    if not settings.elevenlabs_api_key:
        return None
    t_start = time.monotonic()
    logger.info("[STT] ElevenLabs Scribe STT request started | lang_hint=%s", language_hint)
    try:
        async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
            files = {"file": (filename or "question.webm", audio_bytes, normalized_ct)}
            # ElevenLabs Scribe v1 STT — model must be scribe_v1 for the STT endpoint
            payload: dict = {"model_id": "scribe_v1"}
            if language_hint == "hi":
                payload["language_code"] = "hi"
            # For english and hinglish we do NOT force a language so Scribe auto-detects
            resp = await client.post(
                "https://api.elevenlabs.io/v1/speech-to-text",
                headers={"xi-api-key": settings.elevenlabs_api_key},
                data=payload,
                files=files,
            )
            elapsed = time.monotonic() - t_start
            logger.info(
                "[STT] ElevenLabs STT response status: %d | elapsed=%.2fs",
                resp.status_code,
                elapsed,
            )
            resp.raise_for_status()
            result = resp.json()
        transcript = result.get("text", "").strip()
        # ElevenLabs Scribe returns per-word confidence in `words`; use average if available
        words = result.get("words") or []
        if words and all(isinstance(w, dict) and "confidence" in w for w in words):
            conf = sum(float(w["confidence"]) for w in words) / len(words)
        else:
            conf = 0.80 if transcript else 0.0
        logger.info(
            "[STT] ElevenLabs transcript='%.60s...' | confidence=%.2f",
            transcript,
            conf,
        )
        reliable, rej = validate_transcript_reliability(transcript, conf)
        lang_res = detect_language(transcript or "hello", explicit_hint=language_hint)
        return TranscriptionResponse(
            transcript=transcript if reliable else "",
            detected_language=lang_res.language,
            bcp47_tag=lang_res.bcp47_tag,
            provider="elevenlabs:scribe_v1",
            browser_fallback_recommended=False,
            confidence=conf,
            is_reliable=reliable,
            rejection_reason=rej,
            stt_language_code=language_hint or "en",
        )
    except Exception as exc:
        logger.warning("[STT] ElevenLabs STT failed: %s — %s", type(exc).__name__, str(exc))
        return None


async def transcribe_audio(
    audio_bytes: bytes,
    filename: str,
    content_type: str,
    settings: Settings,
    language_hint: Optional[LanguageCode] = None,
) -> TranscriptionResponse:
    """Transcribe ephemeral student audio with script validation & confidence gating.

    Provider priority:
    1. ElevenLabs Scribe (if key present) — best multilingual, Hindi/English/Hinglish
    2. OpenAI Whisper (if key present)
    3. Gemini (if key present)
    4. Local faster-whisper (if enabled)
    5. Browser web speech fallback
    """
    if not audio_bytes:
        raise ShikshaError("Empty audio recording received.", code="EMPTY_AUDIO", status_code=400)
    if len(audio_bytes) < 350:
        hint = language_hint or "hinglish"
        return TranscriptionResponse(
            transcript="",
            detected_language=hint,
            bcp47_tag=language_to_bcp47(hint),
            provider="audio_validation",
            browser_fallback_recommended=False,
            confidence=0.0,
            is_reliable=False,
            rejection_reason=LOW_CONFIDENCE_MSG,
        )
    if len(audio_bytes) > settings.max_audio_upload_bytes:
        raise ShikshaError(
            "Audio clip is too large. Please keep questions under 30 seconds.",
            code="AUDIO_TOO_LARGE",
            status_code=413,
        )
    normalized_ct = (content_type or "audio/webm").split(";")[0].strip().lower()
    if not any(normalized_ct.startswith(p) for p in ALLOWED_AUDIO_MIME_PREFIXES):
        raise ShikshaError(
            f"Unsupported audio format '{normalized_ct}'.",
            code="UNSUPPORTED_AUDIO_FORMAT",
            status_code=415,
        )

    logger.info(
        "[STT] Transcription started | bytes=%d | content_type=%s | lang_hint=%s",
        len(audio_bytes),
        normalized_ct,
        language_hint,
    )

    # ------------------------------------------------------------------
    # 1. ElevenLabs Scribe (primary — best for Hindi/English/Hinglish)
    # ------------------------------------------------------------------
    el_result = await _try_elevenlabs_stt(audio_bytes, filename, normalized_ct, settings, language_hint)
    if el_result is not None:
        logger.info("[STT] Using ElevenLabs Scribe result | reliable=%s", el_result.is_reliable)
        return el_result

    # ------------------------------------------------------------------
    # 2. OpenAI Whisper
    # ------------------------------------------------------------------
    if settings.openai_api_key:
        logger.info("[STT] Trying OpenAI Whisper | model=%s", settings.openai_stt_model)
        try:
            base = (settings.openai_base_url or "https://api.openai.com/v1").rstrip("/")
            async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
                files = {"file": (filename or "question.webm", audio_bytes, normalized_ct)}
                data: dict = {
                    "model": settings.openai_stt_model,
                    "prompt": (
                        "Indian Class 6-8 student speaking English, Hindi, or Hinglish about science, math, or social science."
                    ),
                }
                if language_hint == "hi":
                    data["language"] = "hi"
                elif language_hint in ("en", "hinglish"):
                    data["language"] = "en"

                resp = await client.post(
                    f"{base}/audio/transcriptions",
                    headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                    data=data,
                    files=files,
                )
                resp.raise_for_status()
                transcript = resp.json().get("text", "").strip()
            conf = 0.88 if transcript else 0.0
            reliable, rej = validate_transcript_reliability(transcript, conf)
            lang_res = detect_language(transcript or "hello", explicit_hint=language_hint)
            logger.info("[STT] OpenAI Whisper transcript='%.60s...' | reliable=%s", transcript, reliable)
            return TranscriptionResponse(
                transcript=transcript if reliable else "",
                detected_language=lang_res.language,
                bcp47_tag=lang_res.bcp47_tag,
                provider=f"openai:{settings.openai_stt_model}",
                browser_fallback_recommended=False,
                confidence=conf,
                is_reliable=reliable,
                rejection_reason=rej,
                stt_language_code=language_hint or "en",
            )
        except Exception as exc:
            logger.warning("[STT] OpenAI Whisper failed: %s", type(exc).__name__)

    # ------------------------------------------------------------------
    # 3. Gemini multimodal transcription
    # ------------------------------------------------------------------
    if settings.gemini_api_key:
        logger.info("[STT] Trying Gemini multimodal | model=%s", settings.gemini_model)
        try:
            b64_audio = base64.b64encode(audio_bytes).decode("ascii")
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
            )
            body = {
                "contents": [
                    {
                        "role": "user",
                        "parts": [
                            {
                                "text": (
                                    "Transcribe this Indian student's voice question accurately ONLY in English, Hindi (Devanagari), "
                                    "or Hinglish. If unclear/silent, return EMPTY. Never output any other language."
                                )
                            },
                            {"inline_data": {"mime_type": normalized_ct, "data": b64_audio}},
                        ],
                    }
                ]
            }
            async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
                resp = await client.post(url, json=body)
                resp.raise_for_status()
                transcript = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            if transcript.upper() == "EMPTY":
                transcript = ""
            conf = 0.86 if transcript else 0.0
            reliable, rej = validate_transcript_reliability(transcript, conf)
            lang_res = detect_language(transcript or "hello", explicit_hint=language_hint)
            logger.info("[STT] Gemini transcript='%.60s...' | reliable=%s", transcript, reliable)
            return TranscriptionResponse(
                transcript=transcript if reliable else "",
                detected_language=lang_res.language,
                bcp47_tag=lang_res.bcp47_tag,
                provider=f"gemini:{settings.gemini_model}",
                browser_fallback_recommended=False,
                confidence=conf,
                is_reliable=reliable,
                rejection_reason=rej,
                stt_language_code=lang_res.language,
            )
        except Exception as exc:
            logger.warning("[STT] Gemini STT failed: %s", type(exc).__name__)

    # ------------------------------------------------------------------
    # 4. Local faster-whisper
    # ------------------------------------------------------------------
    if settings.local_stt_enabled:
        logger.info("[STT] Trying local faster-whisper | model=%s", settings.local_stt_model)
        try:
            transcript, conf, det_lang = await asyncio.to_thread(
                _run_local_whisper,
                audio_bytes,
                settings.local_stt_model,
                language_hint,
            )
            reliable, rej = validate_transcript_reliability(transcript, conf, det_lang)
            lang_res = detect_language(transcript or "hello", explicit_hint=language_hint)
            logger.info(
                "[STT] Local Whisper transcript='%.60s...' | conf=%.2f | reliable=%s",
                transcript,
                conf,
                reliable,
            )
            return TranscriptionResponse(
                transcript=transcript if reliable else "",
                detected_language=lang_res.language,
                bcp47_tag=lang_res.bcp47_tag,
                provider=f"local:faster-whisper-{settings.local_stt_model}",
                browser_fallback_recommended=False,
                confidence=conf,
                is_reliable=reliable,
                rejection_reason=rej,
                stt_language_code=det_lang,
            )
        except Exception as exc:
            logger.warning("[STT] Local faster-whisper STT failed: %s", type(exc).__name__)

    # ------------------------------------------------------------------
    # 5. All providers failed — recommend browser fallback
    # ------------------------------------------------------------------
    logger.warning("[STT] All STT providers failed or unconfigured. Recommending browser fallback.")
    hint = language_hint or "hinglish"
    return TranscriptionResponse(
        transcript="",
        detected_language=hint,
        bcp47_tag=language_to_bcp47(hint),
        provider="browser_web_speech_fallback",
        browser_fallback_recommended=True,
        confidence=0.0,
        is_reliable=False,
        rejection_reason=LOW_CONFIDENCE_MSG,
    )
