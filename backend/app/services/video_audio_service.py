from __future__ import annotations

import asyncio
import base64
import hashlib
import logging
import os
import shutil
from pathlib import Path
from typing import Optional

from app.core.config import Settings
from app.core.exceptions import ShikshaError
from app.providers.tts_provider import synthesize_audio
from app.schemas.video import VideoPlanSpec
from app.schemas.voice import SynthesizeRequest

logger = logging.getLogger(__name__)

BACKEND_ROOT = Path(__file__).resolve().parents[2]
AUDIO_CACHE_DIR = BACKEND_ROOT / "storage" / "audio_cache"


def find_ffprobe_binary() -> Optional[str]:
    return (
        shutil.which("ffprobe")
        or ("/opt/homebrew/bin/ffprobe" if Path("/opt/homebrew/bin/ffprobe").exists() else None)
        or ("/usr/local/bin/ffprobe" if Path("/usr/local/bin/ffprobe").exists() else None)
    )


async def probe_audio_duration_seconds(audio_path: Path) -> Optional[float]:
    ffprobe = find_ffprobe_binary()
    if not ffprobe or not audio_path.exists():
        return None
    try:
        proc = await asyncio.create_subprocess_exec(
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await proc.communicate()
        if proc.returncode == 0 and stdout:
            val = float(stdout.decode("utf-8").strip())
            if val > 0.2:
                return val
    except Exception as exc:
        logger.warning("[VIDEO_AUDIO] ffprobe failed for %s: %s", audio_path.name, exc)
    return None


async def synthesize_scene_narrations(
    plan: VideoPlanSpec,
    assets_audio_dir: Path,
    settings: Settings,
) -> VideoPlanSpec:
    """Synthesize ElevenLabs MP3 narration per scene, reuse audio cache, and align scene timings."""
    assets_audio_dir.mkdir(parents=True, exist_ok=True)
    AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    cursor = 0.0
    for scene in plan.scenes:
        cache_hash = hashlib.sha256(
            f"{plan.language}|{settings.elevenlabs_voice_id}|{settings.elevenlabs_model_id}|{scene.narration}".encode(
                "utf-8"
            )
        ).hexdigest()[:24]
        cached_mp3 = AUDIO_CACHE_DIR / f"{cache_hash}.mp3"
        scene_filename = f"scene_{scene.scene_number:02d}.mp3"
        target_mp3 = assets_audio_dir / scene_filename

        if cached_mp3.exists() and cached_mp3.stat().st_size > 500:
            logger.info("[VIDEO_AUDIO] Reusing cached ElevenLabs MP3 for scene %d (%s)", scene.scene_number, cache_hash)
            shutil.copy2(cached_mp3, target_mp3)
        else:
            logger.info("[VIDEO_AUDIO] Synthesizing ElevenLabs narration for scene %d", scene.scene_number)
            tts_res = await synthesize_audio(
                SynthesizeRequest(
                    text=scene.narration,
                    language=plan.language,
                    rate=0.95,
                    cue_id=f"video-{plan.video_id}-s{scene.scene_number}",
                    voice_style="warm_teacher",
                ),
                settings,
            )
            if tts_res.use_browser_tts or not tts_res.audio_base64:
                raise ShikshaError(
                    "Video generation requires server-side neural TTS (ElevenLabs, Sarvam, or OpenAI). "
                    "Browser speech synthesis cannot be embedded into MP4 videos.",
                    code="VIDEO_TTS_UNAVAILABLE",
                    status_code=503,
                )
            audio_bytes = base64.b64decode(tts_res.audio_base64)
            target_mp3.write_bytes(audio_bytes)
            cached_mp3.write_bytes(audio_bytes)

        probed_dur = await probe_audio_duration_seconds(target_mp3)
        # Ensure scene lasts at least as long as the spoken audio + 0.65s transition breathing room
        scene_dur = round(max(6.0, (probed_dur + 0.65) if probed_dur else scene.duration_seconds), 2)
        scene.start_seconds = round(cursor, 2)
        scene.duration_seconds = scene_dur
        scene.audio_filename = scene_filename
        cursor += scene_dur
        logger.info(
            "[VIDEO_AUDIO] Scene %d aligned | audio=%.2fs | scene_start=%.2fs | scene_dur=%.2fs",
            scene.scene_number,
            probed_dur or 0.0,
            scene.start_seconds,
            scene.duration_seconds,
        )

    plan.total_duration_seconds = round(cursor, 2)
    return plan
