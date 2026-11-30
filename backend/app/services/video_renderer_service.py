from __future__ import annotations

import asyncio
import json
import logging
import os
import shutil
import tempfile
import time
import uuid
from pathlib import Path
from typing import Dict, Optional

from app.core.config import Settings
from app.core.exceptions import ShikshaError
from app.schemas.video import VideoGenerateRequest, VideoJobResponse, VideoPlanSpec
from app.services.video_audio_service import synthesize_scene_narrations
from app.services.video_html_builder import build_hyperframes_project
from app.services.video_planner_service import compute_video_cache_key, plan_educational_video

logger = logging.getLogger(__name__)

BACKEND_ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_ROOT.parent
VIDEO_STORAGE_DIR = BACKEND_ROOT / "storage" / "videos"
HYPERFRAMES_BIN = Path(
    os.environ.get(
        "HYPERFRAMES_BIN",
        str(PROJECT_ROOT / "video-renderer" / "node_modules" / ".bin" / "hyperframes"),
    )
)


def is_video_renderer_available(settings: Settings) -> bool:
    has_neural_tts = (
        settings.tts_provider.lower().strip() != "browser"
        and bool(settings.elevenlabs_api_key or settings.sarvam_api_key or settings.openai_api_key)
    )
    return HYPERFRAMES_BIN.exists() and has_neural_tts

_VIDEO_JOBS: Dict[str, VideoJobResponse] = {}


def _build_sub_env() -> Dict[str, str]:
    env = os.environ.copy()
    extra_paths = ["/opt/homebrew/bin", "/usr/local/bin", str(PROJECT_ROOT / "video-renderer" / "node_modules" / ".bin")]
    env["PATH"] = ":".join(extra_paths + [env.get("PATH", "")])
    return env


def _format_vtt_ts(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs = ms_total // 3_600_000
    mins = (ms_total % 3_600_000) // 60_000
    secs = (ms_total % 60_000) // 1000
    ms = ms_total % 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d}.{ms:03d}"


def _write_vtt_captions(plan: VideoPlanSpec, vtt_path: Path) -> None:
    lines = ["WEBVTT", ""]
    for sc in plan.scenes:
        start_ts = _format_vtt_ts(sc.start_seconds)
        end_ts = _format_vtt_ts(sc.start_seconds + sc.duration_seconds - 0.1)
        lines.append(f"{sc.scene_number}")
        lines.append(f"{start_ts} --> {end_ts}")
        lines.append(sc.caption_text or sc.narration)
        lines.append("")
    vtt_path.write_text("\n".join(lines), encoding="utf-8")


async def _generate_thumbnail(mp4_path: Path, thumb_path: Path, env: Dict[str, str]) -> None:
    ffmpeg_bin = shutil.which("ffmpeg", path=env["PATH"])
    if not ffmpeg_bin or not mp4_path.exists():
        return
    proc = await asyncio.create_subprocess_exec(
        ffmpeg_bin,
        "-y",
        "-ss",
        "00:00:02.0",
        "-i",
        str(mp4_path),
        "-vframes",
        "1",
        "-vf",
        "scale=960:540",
        str(thumb_path),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=env,
    )
    await proc.communicate()


def get_cached_job(cache_key: str) -> Optional[VideoJobResponse]:
    cache_dir = VIDEO_STORAGE_DIR / cache_key
    mp4_path = cache_dir / "video.mp4"
    meta_path = cache_dir / "metadata.json"
    if mp4_path.exists() and mp4_path.stat().st_size > 10_000 and meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            plan = VideoPlanSpec.model_validate(meta)
            thumb_exists = (cache_dir / "thumbnail.png").exists()
            vtt_exists = (cache_dir / "captions.vtt").exists()
            return VideoJobResponse(
                job_id=f"cached-{cache_key}",
                cache_key=cache_key,
                status="completed",
                progress_pct=100,
                current_stage="Loaded from render cache",
                title=plan.title,
                subject=plan.subject,
                class_level=plan.class_level,
                language=plan.language,
                duration_seconds=plan.total_duration_seconds,
                video_url=f"/api/v1/video/files/{cache_key}/video.mp4",
                thumbnail_url=f"/api/v1/video/files/{cache_key}/thumbnail.png" if thumb_exists else None,
                captions_url=f"/api/v1/video/files/{cache_key}/captions.vtt" if vtt_exists else None,
                scenes=plan.scenes,
                cached=True,
            )
        except Exception as exc:
            logger.warning("[VIDEO_RENDER] Corrupted cache entry %s: %s", cache_key, exc)
    return None


def get_video_job(job_id: str) -> Optional[VideoJobResponse]:
    return _VIDEO_JOBS.get(job_id)


async def _run_render_job(job_id: str, req: VideoGenerateRequest, settings: Settings) -> None:
    t0 = time.monotonic()
    job = _VIDEO_JOBS[job_id]
    tmp_root = Path(tempfile.mkdtemp(prefix=f"shiksha_hf_{job_id}_"))
    project_dir = tmp_root / "project"
    cache_dir = VIDEO_STORAGE_DIR / job.cache_key
    cache_dir.mkdir(parents=True, exist_ok=True)
    env = _build_sub_env()

    try:
        # Stage 1: AI Video Planning
        job.status = "planning"
        job.progress_pct = 15
        job.current_stage = "Planning structured visual scenes..."
        plan = await plan_educational_video(req, settings, video_id=job_id)
        job.title = plan.title
        job.subject = plan.subject
        job.scenes = plan.scenes

        # Stage 2: ElevenLabs Narration Synthesis + FFprobe timing alignment
        job.status = "synthesizing_audio"
        job.progress_pct = 40
        job.current_stage = "Generating ElevenLabs voice narration..."
        plan = await synthesize_scene_narrations(plan, project_dir / "assets" / "audio", settings)
        job.scenes = plan.scenes
        job.duration_seconds = plan.total_duration_seconds

        # Stage 3: Build HyperFrames HTML/CSS/GSAP Composition
        job.status = "rendering_video"
        job.progress_pct = 60
        job.current_stage = "Building HyperFrames composition..."
        build_hyperframes_project(plan, project_dir)

        if not HYPERFRAMES_BIN.exists():
            raise ShikshaError(
                "HyperFrames CLI is not installed in video-renderer/node_modules/.bin/hyperframes.",
                code="HYPERFRAMES_NOT_INSTALLED",
                status_code=500,
            )

        # Stage 4: Render MP4 via HyperFrames CLI
        job.progress_pct = 72
        job.current_stage = f"Rendering {plan.total_duration_seconds:.0f}s MP4 with HyperFrames..."
        out_mp4 = cache_dir / "video.mp4"
        tmp_mp4 = tmp_root / "render.mp4"

        proc = await asyncio.create_subprocess_exec(
            str(HYPERFRAMES_BIN),
            "render",
            "-o",
            str(tmp_mp4),
            "--quiet",
            cwd=str(project_dir),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0 or not tmp_mp4.exists() or tmp_mp4.stat().st_size < 10_000:
            err_tail = (stderr.decode("utf-8", errors="ignore") or stdout.decode("utf-8", errors="ignore"))[-800:]
            raise RuntimeError(f"HyperFrames render failed (exit={proc.returncode}): {err_tail}")

        shutil.move(str(tmp_mp4), str(out_mp4))

        # Stage 5: Thumbnail + WebVTT Captions + Metadata Cache
        job.progress_pct = 92
        job.current_stage = "Generating thumbnail and captions..."
        thumb_path = cache_dir / "thumbnail.png"
        vtt_path = cache_dir / "captions.vtt"
        await _generate_thumbnail(out_mp4, thumb_path, env)
        _write_vtt_captions(plan, vtt_path)
        (cache_dir / "metadata.json").write_text(plan.model_dump_json(indent=2), encoding="utf-8")

        elapsed = round(time.monotonic() - t0, 2)
        job.status = "completed"
        job.progress_pct = 100
        job.current_stage = "Video ready"
        job.video_url = f"/api/v1/video/files/{job.cache_key}/video.mp4"
        job.thumbnail_url = f"/api/v1/video/files/{job.cache_key}/thumbnail.png" if thumb_path.exists() else None
        job.captions_url = f"/api/v1/video/files/{job.cache_key}/captions.vtt"
        job.render_time_seconds = elapsed
        logger.info(
            "[VIDEO_RENDER] Completed job=%s | cache_key=%s | duration=%.2fs | render_time=%.2fs | size=%d bytes",
            job_id,
            job.cache_key,
            plan.total_duration_seconds,
            elapsed,
            out_mp4.stat().st_size,
        )
    except Exception as exc:
        logger.error("[VIDEO_RENDER] Job %s failed: %s", job_id, exc, exc_info=True)
        job.status = "failed"
        job.current_stage = "Render failed"
        job.error_message = str(exc)
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


async def enqueue_video_generation(req: VideoGenerateRequest, settings: Settings) -> VideoJobResponse:
    import hashlib
    answer_source = f"{req.explanation or ''}|{req.narration_script or ''}|{len(req.visual_scenes or [])}"
    answer_digest = hashlib.sha256(answer_source.encode("utf-8")).hexdigest()[:12]
    cache_key = compute_video_cache_key(
        req.question, req.subject, req.class_level, req.language, answer_digest=answer_digest
    )
    if not req.force_regenerate:
        cached = get_cached_job(cache_key)
        if cached is not None:
            _VIDEO_JOBS[cached.job_id] = cached
            return cached

    if not is_video_renderer_available(settings):
        reason = (
            "Server-side neural TTS (ElevenLabs, Sarvam, or OpenAI) is not configured in Demo Mode."
            if not (settings.elevenlabs_api_key or settings.sarvam_api_key or settings.openai_api_key)
            or settings.tts_provider.lower().strip() == "browser"
            else "HyperFrames video renderer binary is not installed in this runtime."
        )
        return VideoJobResponse(
            job_id=f"unavailable-{cache_key[:8]}",
            cache_key=cache_key,
            status="failed",
            progress_pct=0,
            current_stage="Interactive VisualStage active",
            title=req.question[:140],
            subject=req.subject,
            class_level=req.class_level,
            language=req.language,
            error_message=reason,
        )

    job_id = uuid.uuid4().hex[:12]
    job = VideoJobResponse(
        job_id=job_id,
        cache_key=cache_key,
        status="queued",
        progress_pct=5,
        current_stage="Queued for HyperFrames rendering...",
        title=req.question[:140],
        subject=req.subject,
        class_level=req.class_level,
        language=req.language,
    )
    _VIDEO_JOBS[job_id] = job
    asyncio.create_task(_run_render_job(job_id, req, settings))
    return job
