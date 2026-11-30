from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

LanguageCode = Literal["en", "hi", "hinglish"]


class DetectLanguageRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)


class DetectLanguageResponse(BaseModel):
    language: LanguageCode
    bcp47_tag: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    reason: str


class TranscriptionResponse(BaseModel):
    transcript: str
    detected_language: LanguageCode
    bcp47_tag: str
    provider: str
    browser_fallback_recommended: bool = False
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    is_reliable: bool = True
    rejection_reason: Optional[str] = None
    stt_language_code: Optional[str] = None


class SpeechBeat(BaseModel):
    text: str
    pause_after_ms: int = Field(default=260, ge=0, le=2000)


class SynthesizeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2500)
    language: LanguageCode = "hinglish"
    rate: float = Field(default=0.95, ge=0.6, le=1.4)
    cue_id: Optional[str] = None
    voice_style: Literal["warm_teacher", "slow_clear", "encouraging"] = "warm_teacher"


class SynthesizeResponse(BaseModel):
    provider: str
    language: LanguageCode
    bcp47_tag: str
    rate: float
    audio_base64: Optional[str] = None
    mime_type: Optional[str] = None
    use_browser_tts: bool = True
    clean_text: str
    natural_text: str = ""
    cue_id: Optional[str] = None
    voice_identity: str = "Browser SpeechSynthesis (en-IN / hi-IN)"
    estimated_duration_ms: int = 3500
    beats: List[SpeechBeat] = Field(default_factory=list)
    warning: Optional[str] = None
