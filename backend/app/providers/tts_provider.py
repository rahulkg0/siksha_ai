from __future__ import annotations

import base64
import logging
import re
import time
from typing import List

import httpx

from app.core.config import Settings
from app.core.exceptions import ShikshaError
from app.schemas.voice import LanguageCode, SpeechBeat, SynthesizeRequest, SynthesizeResponse
from app.services.language_service import language_to_bcp47
from app.services.safety_service import sanitize_ai_output

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Pronunciation normalisation for educational symbols / abbreviations
# ---------------------------------------------------------------------------
SPEECH_PRONUNCIATION_RULES = (
    (re.compile(r"\bCO2\b|CO₂"), "carbon dioxide"),
    (re.compile(r"\bO2\b|O₂"), "oxygen"),
    (re.compile(r"\bH2O\b|H₂O"), "water"),
    (re.compile(r"m/s²|m/s\^2"), "meters per second squared"),
    (re.compile(r"\bVIBGYOR\b"), "Violet, Indigo, Blue, Green, Yellow, Orange, and Red"),
    (re.compile(r"->|→"), " leads to "),
    (re.compile(r"\s*=\s*"), " equals "),
    (re.compile(r"\b(\d+)/(\d+)\b"), r"\1 by \2"),
)


def normalize_for_natural_speech(text: str, language: LanguageCode) -> str:
    """Convert raw educational text (arrows, formulas, chemical notation) into natural spoken phrasing."""
    spoken = text.strip()
    for pattern, repl in SPEECH_PRONUNCIATION_RULES:
        spoken = pattern.sub(repl, spoken)
    spoken = re.sub(r"\s{2,}", " ", spoken).strip()
    return spoken


def build_speech_beats(text: str, rate: float = 0.95) -> List[SpeechBeat]:
    """Break explanation text into natural sentence-level beats with breathing pauses."""
    raw_chunks = [c.strip() for c in re.split(r"(?<=[.!?।])\s+|\n+", text) if c.strip()]
    if not raw_chunks:
        return [SpeechBeat(text=text.strip(), pause_after_ms=260)]

    beats: List[SpeechBeat] = []
    for chunk in raw_chunks:
        pause = 320 if chunk.endswith(("?", "!", "।")) else 240
        beats.append(
            SpeechBeat(
                text=chunk,
                pause_after_ms=max(160, min(550, int(pause / max(0.7, rate)))),
            )
        )
    return beats


def _estimate_duration_ms(beats: List[SpeechBeat], rate: float) -> int:
    words = sum(len(b.text.split()) for b in beats)
    pauses = sum(b.pause_after_ms for b in beats)
    ms_per_word = 390 / max(0.7, rate)
    return max(2000, min(22000, int(words * ms_per_word + pauses)))


def _pick_tts_provider(settings: Settings) -> str:
    """Return the name of the TTS provider to use.

    Priority:
    1. Explicit ``TTS_PROVIDER`` env var (never ignored unless credentials missing).
    2. Auto-selection: ElevenLabs → Sarvam → OpenAI → browser.

    IMPORTANT: When TTS_PROVIDER=auto and ElevenLabs key is present,
    ElevenLabs is always chosen first. Sarvam/OpenAI are only used when
    ElevenLabs is not configured.
    """
    pref = settings.tts_provider.lower().strip()

    if pref == "browser":
        logger.info("[TTS] Provider forced to: browser (explicit config)")
        return "browser"
    if pref == "elevenlabs":
        if settings.elevenlabs_api_key:
            logger.info("[TTS] Provider forced to: elevenlabs (explicit config)")
            return "elevenlabs"
        logger.error("[TTS] TTS_PROVIDER=elevenlabs but ELEVENLABS_API_KEY is missing!")
        raise ShikshaError(
            "ElevenLabs is configured as TTS provider but ELEVENLABS_API_KEY is not set.",
            code="TTS_CONFIG_ERROR",
            status_code=500,
        )
    if pref == "sarvam":
        if settings.sarvam_api_key:
            return "sarvam"
        raise ShikshaError(
            "TTS_PROVIDER=sarvam but SARVAM_API_KEY is not set.",
            code="TTS_CONFIG_ERROR",
            status_code=500,
        )
    if pref == "openai":
        if settings.openai_api_key:
            return "openai"
        raise ShikshaError(
            "TTS_PROVIDER=openai but OPENAI_API_KEY is not set.",
            code="TTS_CONFIG_ERROR",
            status_code=500,
        )

    # Auto-selection: ElevenLabs first (highest quality, multilingual)
    if settings.elevenlabs_api_key:
        logger.info("[TTS] Auto-selected provider: elevenlabs (key present)")
        return "elevenlabs"
    if settings.sarvam_api_key:
        logger.info("[TTS] Auto-selected provider: sarvam (ElevenLabs key absent)")
        return "sarvam"
    if settings.openai_api_key:
        logger.info("[TTS] Auto-selected provider: openai (ElevenLabs/Sarvam keys absent)")
        return "openai"

    logger.warning("[TTS] No TTS API keys found — falling back to browser speechSynthesis")
    return "browser"


async def synthesize_audio(payload: SynthesizeRequest, settings: Settings) -> SynthesizeResponse:
    """Synthesize conversational teacher speech via pluggable neural TTS providers.

    Diagnostic logs are emitted at every significant step — search for [TTS] in logs.
    API keys are NEVER logged.
    """
    t_start = time.monotonic()

    clean_text = sanitize_ai_output(payload.text)
    natural_text = normalize_for_natural_speech(clean_text, payload.language)
    beats = build_speech_beats(natural_text, payload.rate)
    bcp47 = language_to_bcp47(payload.language)
    est_ms = _estimate_duration_ms(beats, payload.rate)
    pref = settings.tts_provider.lower().strip()
    provider = _pick_tts_provider(settings)
    fallback_warning: str | None = None

    logger.info(
        "[TTS] Selected provider: %s (pref=%s) | lang=%s | rate=%.2f | text_len=%d chars",
        provider,
        pref,
        payload.language,
        payload.rate,
        len(natural_text),
    )

    # ------------------------------------------------------------------
    # ElevenLabs TTS
    # ------------------------------------------------------------------
    if provider == "elevenlabs":
        voice_id = settings.elevenlabs_voice_id
        model_id = settings.elevenlabs_model_id
        logger.info("[TTS] ElevenLabs request started | voice_id=%s | model_id=%s", voice_id, model_id)
        try:
            async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
                resp = await client.post(
                    f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
                    headers={
                        "xi-api-key": settings.elevenlabs_api_key,
                        "Accept": "audio/mpeg",
                        "Content-Type": "application/json",
                    },
                    json={
                        "text": natural_text,
                        "model_id": model_id,
                        "voice_settings": {
                            "stability": 0.45,
                            "similarity_boost": 0.78,
                            "style": 0.0,
                            "use_speaker_boost": True,
                        },
                    },
                )
            elapsed = time.monotonic() - t_start
            logger.info(
                "[TTS] ElevenLabs API response status: %d | elapsed=%.2fs",
                resp.status_code,
                elapsed,
            )
            resp.raise_for_status()
            audio_bytes = resp.content
            if not audio_bytes:
                raise ValueError("ElevenLabs returned empty audio body")
            audio_b64 = base64.b64encode(audio_bytes).decode("ascii")
            logger.info(
                "[TTS] Audio generated: elevenlabs | bytes=%d | mime=audio/mpeg | provider=elevenlabs:%s",
                len(audio_bytes),
                model_id,
            )
            return SynthesizeResponse(
                provider=f"elevenlabs:{model_id}",
                language=payload.language,
                bcp47_tag=bcp47,
                rate=payload.rate,
                audio_base64=audio_b64,
                mime_type="audio/mpeg",
                use_browser_tts=False,
                clean_text=clean_text,
                natural_text=natural_text,
                cue_id=payload.cue_id,
                voice_identity="Shiksha Neural Teacher (ElevenLabs)",
                estimated_duration_ms=est_ms,
                beats=beats,
            )
        except ShikshaError:
            raise
        except httpx.HTTPStatusError as exc:
            elapsed = time.monotonic() - t_start
            status_code = exc.response.status_code
            detail_type = ""
            detail_code = ""
            detail_message = ""
            request_id = ""
            try:
                err_body = exc.response.json()
                err_detail = err_body.get("detail") if isinstance(err_body, dict) else None
                if isinstance(err_detail, dict):
                    detail_type = str(err_detail.get("type") or "")
                    detail_code = str(err_detail.get("code") or "")
                    detail_message = str(err_detail.get("message") or "")
                    request_id = str(err_detail.get("request_id") or "")
                elif isinstance(err_detail, str):
                    detail_message = err_detail
            except Exception:
                detail_message = exc.response.text[:300] if exc.response is not None else str(exc)

            logger.error(
                "[TTS] ElevenLabs HTTP %d after %.2fs | type=%s | code=%s | request_id=%s | message=%s",
                status_code,
                elapsed,
                detail_type or "unknown",
                detail_code or "unknown",
                request_id or "none",
                detail_message or str(exc),
            )

            if status_code == 402:
                if detail_code == "paid_plan_required" or "library voices" in detail_message.lower():
                    msg = (
                        f"ElevenLabs voice '{voice_id}' is restricted on Free tier (HTTP 402: {detail_code or 'paid_plan_required'}). "
                        "Select a premade voice ID in ELEVENLABS_VOICE_ID or use browser speech fallback."
                    )
                elif detail_code == "quota_exceeded":
                    msg = f"ElevenLabs credit quota exceeded (HTTP 402: {detail_code})."
                else:
                    msg = f"ElevenLabs payment/plan restriction (HTTP 402): {detail_message or 'Request blocked by billing rule.'}"
                http_status = 402
            elif status_code == 401:
                msg = "ElevenLabs authentication failed (HTTP 401). Check ELEVENLABS_API_KEY."
                http_status = 401
            elif status_code == 403:
                msg = "ElevenLabs access forbidden (HTTP 403). Verify ELEVENLABS_VOICE_ID and key permissions."
                http_status = 403
            else:
                msg = f"ElevenLabs TTS failed (HTTP {status_code}): {detail_message or str(exc)}"
                http_status = status_code if 400 <= status_code < 600 else 502

            # Explicit provider selection surfaces the exact 401/402/403 error; auto mode falls through gracefully.
            if pref == "elevenlabs":
                raise ShikshaError(msg, code="TTS_ELEVENLABS_ERROR", status_code=http_status) from exc
            fallback_warning = msg
            if settings.sarvam_api_key:
                provider = "sarvam"
            elif settings.openai_api_key:
                provider = "openai"
            else:
                provider = "browser"
        except Exception as exc:
            elapsed = time.monotonic() - t_start
            logger.error("[TTS] ElevenLabs TTS FAILED after %.2fs: %s", elapsed, type(exc).__name__)
            msg = f"ElevenLabs TTS connection failed ({type(exc).__name__})."
            if pref == "elevenlabs":
                raise ShikshaError(
                    f"{msg} Check network connectivity and ElevenLabs configuration.",
                    code="TTS_ELEVENLABS_ERROR",
                    status_code=502,
                ) from exc
            fallback_warning = msg
            if settings.sarvam_api_key:
                provider = "sarvam"
            elif settings.openai_api_key:
                provider = "openai"
            else:
                provider = "browser"

    # ------------------------------------------------------------------
    # Sarvam TTS (only reached when explicitly configured or auto without ElevenLabs key)
    # ------------------------------------------------------------------
    if provider == "sarvam" and settings.sarvam_api_key:
        logger.info("[TTS] Sarvam TTS request started | speaker=%s", settings.sarvam_tts_speaker)
        try:
            async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
                resp = await client.post(
                    "https://api.sarvam.ai/text-to-speech",
                    headers={"api-subscription-key": settings.sarvam_api_key},
                    json={
                        "inputs": [natural_text[:500]],
                        "target_language_code": "hi-IN" if payload.language != "en" else "en-IN",
                        "speaker": settings.sarvam_tts_speaker,
                        "pace": payload.rate,
                        "model": "bulbul:v2",
                    },
                )
                elapsed = time.monotonic() - t_start
                logger.info("[TTS] Sarvam API response status: %d | elapsed=%.2fs", resp.status_code, elapsed)
                resp.raise_for_status()
                audios = resp.json().get("audios") or []
                if audios:
                    logger.info("[TTS] Audio generated: sarvam:bulbul-v2 | mime=audio/wav")
                    return SynthesizeResponse(
                        provider="sarvam:bulbul-v2",
                        language=payload.language,
                        bcp47_tag=bcp47,
                        rate=payload.rate,
                        audio_base64=audios[0],
                        mime_type="audio/wav",
                        use_browser_tts=False,
                        clean_text=clean_text,
                        natural_text=natural_text,
                        cue_id=payload.cue_id,
                        voice_identity=f"Sarvam ({settings.sarvam_tts_speaker})",
                        estimated_duration_ms=est_ms,
                        beats=beats,
                    )
        except httpx.HTTPStatusError as exc:
            sc = exc.response.status_code
            logger.error("[TTS] Sarvam TTS HTTP %d", sc)
            fallback_warning = (
                "Sarvam authentication failed (HTTP 401). Check SARVAM_API_KEY."
                if sc == 401
                else f"Sarvam TTS failed (HTTP {sc}). Using browser voice fallback."
            )
            if pref == "sarvam":
                raise ShikshaError(fallback_warning, code="TTS_SARVAM_ERROR", status_code=sc if sc in (401, 402, 403) else 502) from exc
        except Exception as exc:
            logger.error("[TTS] Sarvam TTS FAILED: %s", type(exc).__name__)
            fallback_warning = f"Sarvam TTS unavailable ({type(exc).__name__}). Using browser voice fallback."

    # ------------------------------------------------------------------
    # OpenAI TTS (only reached when explicitly configured or auto without ElevenLabs/Sarvam)
    # ------------------------------------------------------------------
    if provider == "openai" and settings.openai_api_key:
        logger.info("[TTS] OpenAI TTS request started | model=%s | voice=%s", settings.openai_tts_model, settings.openai_tts_voice)
        try:
            base = (settings.openai_base_url or "https://api.openai.com/v1").rstrip("/")
            instructions = (
                "Speak like a warm, encouraging Indian school teacher for ages 11-14. "
                "Use clear natural pauses, conversational warmth, and accurate Indian English / Hindi pronunciation."
            )
            body: dict = {
                "model": settings.openai_tts_model,
                "voice": settings.openai_tts_voice,
                "input": natural_text,
                "speed": payload.rate,
                "response_format": "mp3",
            }
            if "gpt-4o" in settings.openai_tts_model:
                body["instructions"] = instructions

            async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
                resp = await client.post(
                    f"{base}/audio/speech",
                    headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                    json=body,
                )
                elapsed = time.monotonic() - t_start
                logger.info("[TTS] OpenAI API response status: %d | elapsed=%.2fs", resp.status_code, elapsed)
                resp.raise_for_status()
                audio_b64 = base64.b64encode(resp.content).decode("ascii")
            logger.info("[TTS] Audio generated: openai:%s | mime=audio/mpeg", settings.openai_tts_model)
            return SynthesizeResponse(
                provider=f"openai:{settings.openai_tts_model}",
                language=payload.language,
                bcp47_tag=bcp47,
                rate=payload.rate,
                audio_base64=audio_b64,
                mime_type="audio/mpeg",
                use_browser_tts=False,
                clean_text=clean_text,
                natural_text=natural_text,
                cue_id=payload.cue_id,
                voice_identity=f"Shiksha OpenAI ({settings.openai_tts_voice})",
                estimated_duration_ms=est_ms,
                beats=beats,
            )
        except httpx.HTTPStatusError as exc:
            sc = exc.response.status_code
            logger.error("[TTS] OpenAI TTS HTTP %d", sc)
            fallback_warning = (
                "OpenAI TTS authentication failed (HTTP 401). Check OPENAI_API_KEY."
                if sc == 401
                else (
                    "OpenAI TTS billing/quota exceeded (HTTP 402)."
                    if sc == 402
                    else f"OpenAI TTS failed (HTTP {sc}). Using browser voice fallback."
                )
            )
            if pref == "openai":
                raise ShikshaError(fallback_warning, code="TTS_OPENAI_ERROR", status_code=sc if sc in (401, 402, 403) else 502) from exc
        except Exception as exc:
            logger.error("[TTS] OpenAI TTS FAILED: %s", type(exc).__name__)
            fallback_warning = f"OpenAI TTS unavailable ({type(exc).__name__}). Using browser voice fallback."

    # ------------------------------------------------------------------
    # Browser speech synthesis fallback (last resort / explicit browser config)
    # ------------------------------------------------------------------
    logger.info("[TTS] Using browser_speech_synthesis (use_browser_tts=True)")
    return SynthesizeResponse(
        provider="browser_speech_synthesis",
        language=payload.language,
        bcp47_tag=bcp47,
        rate=payload.rate,
        audio_base64=None,
        mime_type=None,
        use_browser_tts=True,
        clean_text=clean_text,
        natural_text=natural_text,
        cue_id=payload.cue_id,
        voice_identity="Browser SpeechSynthesis (en-IN / hi-IN)",
        estimated_duration_ms=est_ms,
        beats=beats,
        warning=fallback_warning,
    )
