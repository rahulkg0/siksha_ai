from __future__ import annotations

import re

from app.schemas.voice import DetectLanguageResponse, LanguageCode

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
ASCII_LETTER_RE = re.compile(r"[a-zA-Z]")

HINGLISH_MARKERS = {
    "kya",
    "kaise",
    "kyun",
    "kyunki",
    "samjhao",
    "samjha",
    "batao",
    "bataiye",
    "hota",
    "hoti",
    "hote",
    "hai",
    "hain",
    "mein",
    "aur",
    "paani",
    "suraj",
    "paudhe",
    "prakash",
    "sanshleshan",
    "bijli",
    "bhinn",
    "ganit",
    "vigyan",
    "saral",
    "udaharan",
    "aasaan",
    "mujhe",
    "hum",
    "aap",
    "nahi",
    "haan",
    "matlab",
}


def detect_language(text: str, explicit_hint: LanguageCode | None = None) -> DetectLanguageResponse:
    """Detect English, Hindi (Devanagari), or Hinglish (code-switched)."""
    cleaned = text.strip()
    lower = cleaned.lower()

    # Explicit user request overrides script heuristics
    if "in hindi" in lower or "hindi mein" in lower or "हिन्दी में" in lower or "हिंदी में" in lower:
        return DetectLanguageResponse(
            language="hi",
            bcp47_tag="hi-IN",
            confidence=0.98,
            reason="Explicit request for Hindi explanation",
        )
    if "in hinglish" in lower or "hinglish mein" in lower:
        return DetectLanguageResponse(
            language="hinglish",
            bcp47_tag="hi-IN",
            confidence=0.98,
            reason="Explicit request for Hinglish explanation",
        )
    if "in english" in lower and not DEVANAGARI_RE.search(cleaned):
        return DetectLanguageResponse(
            language="en",
            bcp47_tag="en-IN",
            confidence=0.96,
            reason="Explicit request for English explanation",
        )

    devanagari_chars = len(DEVANAGARI_RE.findall(cleaned))
    latin_chars = len(ASCII_LETTER_RE.findall(cleaned))
    tokens = set(re.findall(r"[a-zA-Z]+", lower))
    hinglish_hits = tokens.intersection(HINGLISH_MARKERS)

    if devanagari_chars > 0 and latin_chars > 6:
        return DetectLanguageResponse(
            language="hinglish",
            bcp47_tag="hi-IN",
            confidence=0.92,
            reason="Mixed Devanagari and Latin script detected",
        )
    if devanagari_chars > 0:
        return DetectLanguageResponse(
            language="hi",
            bcp47_tag="hi-IN",
            confidence=0.96,
            reason="Devanagari script detected",
        )
    if len(hinglish_hits) >= 2 or (len(hinglish_hits) == 1 and len(tokens) <= 8):
        return DetectLanguageResponse(
            language="hinglish",
            bcp47_tag="hi-IN",
            confidence=0.90,
            reason=f"Hinglish vocabulary detected: {', '.join(sorted(hinglish_hits)[:3])}",
        )

    if explicit_hint in ("en", "hi", "hinglish") and len(tokens) <= 3:
        tag = "en-IN" if explicit_hint == "en" else "hi-IN"
        return DetectLanguageResponse(
            language=explicit_hint,
            bcp47_tag=tag,
            confidence=0.75,
            reason="Short utterance using student's preferred language",
        )

    return DetectLanguageResponse(
        language="en",
        bcp47_tag="en-IN",
        confidence=0.88,
        reason="English text detected",
    )


def language_to_bcp47(language: LanguageCode) -> str:
    return "en-IN" if language == "en" else "hi-IN"
