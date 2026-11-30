from __future__ import annotations

import re

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse

from app.api.deps import enforce_ai_rate_limit, get_current_student
from app.core.config import Settings, get_settings
from app.core.exceptions import NotFoundError, ShikshaError
from app.db.models import Student
from app.schemas.video import VideoGenerateRequest, VideoJobResponse
from app.services.video_renderer_service import (
    VIDEO_STORAGE_DIR,
    enqueue_video_generation,
    get_video_job,
)

router = APIRouter(prefix="/api/v1/video", tags=["video"])

CACHE_KEY_RE = re.compile(r"^[a-f0-9]{16,32}$")
ALLOWED_FILES = {
    "video.mp4": "video/mp4",
    "thumbnail.png": "image/png",
    "captions.vtt": "text/vtt; charset=utf-8",
}


@router.post("/generate", response_model=VideoJobResponse, dependencies=[Depends(enforce_ai_rate_limit)])
async def generate_video(
    payload: VideoGenerateRequest,
    _student: Student = Depends(get_current_student),
    settings: Settings = Depends(get_settings),
) -> VideoJobResponse:
    """Enqueue an asynchronous HyperFrames explainer video render job (non-blocking)."""
    return await enqueue_video_generation(payload, settings)


@router.get("/jobs/{job_id}", response_model=VideoJobResponse)
async def get_job_status(
    job_id: str,
    _student: Student = Depends(get_current_student),
) -> VideoJobResponse:
    job = get_video_job(job_id)
    if job is None:
        raise NotFoundError(f"Video render job '{job_id}' not found.")
    return job


@router.get("/files/{cache_key}/{filename}")
async def serve_video_artifact(cache_key: str, filename: str) -> FileResponse:
    if not CACHE_KEY_RE.match(cache_key) or filename not in ALLOWED_FILES:
        raise ShikshaError("Invalid video artifact path.", code="INVALID_VIDEO_PATH", status_code=400)
    target = VIDEO_STORAGE_DIR / cache_key / filename
    if not target.exists():
        raise NotFoundError("Video artifact not found.")
    return FileResponse(
        path=target,
        media_type=ALLOWED_FILES[filename],
        headers={"Accept-Ranges": "bytes", "Cache-Control": "public, max-age=3600"},
    )
