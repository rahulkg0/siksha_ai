from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from typing import Any, Dict, Optional, Tuple

import httpx

from app.core.config import Settings

logger = logging.getLogger(__name__)


def pick_llm_provider(settings: Settings) -> str:
    pref = settings.ai_provider.lower().strip()
    if pref == "local":
        return "local"
    if pref == "gemini" and settings.gemini_api_key:
        return "gemini"
    if pref == "openai" and settings.openai_api_key:
        return "openai"
    if pref == "ollama" and settings.ollama_base_url:
        return "ollama"
    if settings.gemini_api_key:
        return "gemini"
    if settings.openai_api_key:
        return "openai"
    if settings.ollama_base_url:
        return "ollama"
    return "local"


def _extract_json_block(raw: str) -> Dict[str, Any]:
    # Strip reasoning model <think>...</think> blocks if present
    cleaned = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL | re.IGNORECASE).strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Extract outermost {...} JSON object if model emitted prose around JSON
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


async def _post_gemini_json(
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> Optional[Dict[str, Any]]:
    if not settings.gemini_api_key:
        return None
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
    )
    body = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "responseMimeType": "application/json",
        },
    }
    async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
        resp = await client.post(url, json=body)
        resp.raise_for_status()
        data = resp.json()
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return _extract_json_block(text)


async def _post_openai_json(
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> Optional[Dict[str, Any]]:
    if not settings.openai_api_key:
        return None
    t0 = time.monotonic()
    base = (settings.openai_base_url or "https://api.openai.com/v1").rstrip("/")
    url = f"{base}/chat/completions"
    headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
    if "openrouter.ai" in base:
        headers["HTTP-Referer"] = "https://shiksha-ai.local"
        headers["X-Title"] = "Shiksha AI"

    body: Dict[str, Any] = {
        "model": settings.openai_model,
        "temperature": temperature,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    logger.info("[LLM] Request started | model=%s | endpoint=%s", settings.openai_model, base)
    async with httpx.AsyncClient(timeout=max(settings.ai_request_timeout_seconds, 45.0)) as client:
        resp = await client.post(url, headers=headers, json=body)
        if resp.status_code == 400 and "response_format" in body:
            # Some OpenRouter free/reasoning models reject response_format=json_object
            body.pop("response_format", None)
            resp = await client.post(url, headers=headers, json=body)
        logger.info("[LLM] Response status=%d | model=%s | elapsed=%.2fs", resp.status_code, settings.openai_model, time.monotonic() - t0)
        resp.raise_for_status()
        data = resp.json()
    text = data["choices"][0]["message"]["content"]
    return _extract_json_block(text)


async def _post_ollama_json(
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> Optional[Dict[str, Any]]:
    if not settings.ollama_base_url:
        return None
    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
    body = {
        "model": settings.ollama_model,
        "stream": False,
        "format": "json",
        "options": {"temperature": temperature},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    async with httpx.AsyncClient(timeout=settings.ai_request_timeout_seconds) as client:
        resp = await client.post(url, json=body)
        resp.raise_for_status()
        data = resp.json()
    text = data["message"]["content"]
    return _extract_json_block(text)


async def generate_structured_json(
    settings: Settings,
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.35,
    max_retries: int = 1,
) -> Tuple[Optional[Dict[str, Any]], str]:
    """Call configured LLM provider with JSON enforcement, timeout handling, and clean fallback."""
    provider = pick_llm_provider(settings)
    if provider == "local":
        return None, "shiksha_dynamic_engine"

    for attempt in range(max_retries + 1):
        try:
            if provider == "gemini":
                parsed = await _post_gemini_json(settings, system_prompt, user_prompt, temperature)
                if isinstance(parsed, dict):
                    return parsed, f"gemini:{settings.gemini_model}"
            elif provider == "openai":
                parsed = await _post_openai_json(settings, system_prompt, user_prompt, temperature)
                if isinstance(parsed, dict):
                    return parsed, f"openai:{settings.openai_model}"
            elif provider == "ollama":
                parsed = await _post_ollama_json(settings, system_prompt, user_prompt, temperature)
                if isinstance(parsed, dict):
                    return parsed, f"ollama:{settings.ollama_model}"
        except httpx.HTTPStatusError as exc:
            sc = exc.response.status_code
            hint = (
                "invalid API key (HTTP 401)"
                if sc == 401
                else ("insufficient credits / billing required (HTTP 402)" if sc == 402 else f"HTTP {sc}")
            )
            logger.warning("LLM provider %s attempt %d failed: %s; falling back safely", provider, attempt + 1, hint)
            if sc in (401, 402, 403):
                break
            if attempt < max_retries:
                await asyncio.sleep(0.3)
        except Exception as exc:
            logger.warning(
                "LLM provider %s attempt %d failed (%s)",
                provider,
                attempt + 1,
                type(exc).__name__,
            )
            if attempt < max_retries:
                await asyncio.sleep(0.3)

    return None, "shiksha_dynamic_engine"
