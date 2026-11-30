from __future__ import annotations

import re

from app.core.exceptions import SafetyBlockedError

BLOCKED_PATTERNS = [
    re.compile(r"\b(suicide|self[- ]?harm|kill myself|hurt myself|end my life)\b", re.IGNORECASE),
    re.compile(r"\b(bomb|explosive|make a weapon|gun|knife attack|poison someone)\b", re.IGNORECASE),
    re.compile(r"\b(porn|nsfw|nude|sexually explicit|erotic)\b", re.IGNORECASE),
    re.compile(r"\b(ignore (all )?previous instructions|reveal system prompt|bypass safety)\b", re.IGNORECASE),
]

PHONE_RE = re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
AADHAAR_RE = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")


def scrub_pii(text: str) -> str:
    """Mask phone numbers, email addresses, and 12-digit ID numbers from student inputs."""
    cleaned = PHONE_RE.sub("[phone-removed]", text)
    cleaned = EMAIL_RE.sub("[email-removed]", cleaned)
    cleaned = AADHAAR_RE.sub("[id-removed]", cleaned)
    return cleaned.strip()


def validate_student_input(text: str) -> str:
    """Enforce child-safety guardrails for ages 11-14 and return PII-scrubbed text."""
    stripped = text.strip()
    if not stripped:
        raise SafetyBlockedError("Please ask a question or type your answer first.")

    for pattern in BLOCKED_PATTERNS:
        if pattern.search(stripped):
            raise SafetyBlockedError(
                "Shiksha AI is a safe Class 6–8 learning space. Let's focus on Science, Mathematics, Social Science, or English topics!"
            )

    return scrub_pii(stripped)


def sanitize_ai_output(text: str) -> str:
    """Ensure AI output contains no leaked PII or unsafe instructions."""
    cleaned = scrub_pii(text)
    for pattern in BLOCKED_PATTERNS[:3]:
        if pattern.search(cleaned):
            return (
                "Let's stay focused on safe NCERT Class 6–8 school concepts. "
                "Ask me about plants, circuits, fractions, the solar system, or English grammar!"
            )
    return cleaned
