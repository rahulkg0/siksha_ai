from __future__ import annotations

import asyncio
import json
import logging
from typing import Optional

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import enforce_ai_rate_limit, get_current_student
from app.core.config import Settings, get_settings
from app.core.security import decode_access_token
from app.db.models import Student
from app.db.session import get_db, get_session_factory
from app.schemas.teaching import (
    AskRequest,
    EvaluateAnswerRequest,
    EvaluateAnswerResponse,
    FollowUpRequest,
    TeachingResponse,
)
from app.services.ai_teaching_service import ask_teacher, handle_followup
from app.services.auth_service import get_student_by_id
from app.services.av_sync_service import build_sync_cue_packet, list_step_timelines
from app.services.evaluation_service import evaluate_student_answer

logger = logging.getLogger(__name__)
router = APIRouter(tags=["teaching"])


@router.post("/api/v1/teach/ask", response_model=TeachingResponse, dependencies=[Depends(enforce_ai_rate_limit)])
async def teach_ask(
    payload: AskRequest,
    student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> TeachingResponse:
    return await ask_teacher(db, student, payload, settings)


@router.post("/api/v1/teach/followup", response_model=TeachingResponse, dependencies=[Depends(enforce_ai_rate_limit)])
async def teach_followup(
    payload: FollowUpRequest,
    student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> TeachingResponse:
    return await handle_followup(db, student, payload, settings)


@router.post("/api/v1/teach/evaluate", response_model=EvaluateAnswerResponse, dependencies=[Depends(enforce_ai_rate_limit)])
async def teach_evaluate(
    payload: EvaluateAnswerRequest,
    student: Student = Depends(get_current_student),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> EvaluateAnswerResponse:
    return await evaluate_student_answer(db, student, payload, settings)


@router.websocket("/api/v1/ws/tutor")
async def tutor_websocket(
    websocket: WebSocket,
    settings: Settings = Depends(get_settings),
) -> None:
    """Real-time tutoring WebSocket with progressive scene streaming, synchronized audio/visual cues, and barge-in."""
    token = websocket.query_params.get("token") or websocket.cookies.get(settings.cookie_name)
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    try:
        student_id = decode_access_token(token, settings)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    session_factory = get_session_factory()
    async with session_factory() as db:
        student = await get_student_by_id(db, student_id)
    if student is None:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await websocket.accept()
    active_turn_task: Optional[asyncio.Task] = None

    async def cancel_active_turn() -> None:
        nonlocal active_turn_task
        if active_turn_task and not active_turn_task.done():
            active_turn_task.cancel()
            try:
                await active_turn_task
            except asyncio.CancelledError:
                pass
        active_turn_task = None

    async def stream_lesson_turn(msg_type: str, data: dict) -> None:
        try:
            await websocket.send_json({"type": "status", "state": "thinking"})
            include_audio = bool(data.pop("include_audio", False))

            async with session_factory() as db:
                if msg_type == "ask":
                    req = AskRequest(**data)
                    result = await ask_teacher(db, student, req, settings)
                elif msg_type == "followup":
                    req_f = FollowUpRequest(**data)
                    result = await handle_followup(db, student, req_f, settings)
                else:
                    return

            await websocket.send_json(
                {
                    "type": "lesson_meta",
                    "session_id": result.session_id,
                    "topic_slug": result.topic_slug,
                    "topic_title": result.topic_title,
                    "subject": result.subject,
                    "class_level": result.class_level,
                    "difficulty_level": result.difficulty_level,
                    "detected_language": result.detected_language,
                    "summary_text": result.summary_text,
                    "provider": result.provider,
                    "question_analysis": result.question_analysis.model_dump() if result.question_analysis else None,
                    "tutor_strategy": result.tutor_strategy,
                    "visual_plan": result.visual_plan.model_dump(),
                    "timeline": list_step_timelines(result.visual_plan),
                }
            )
            await websocket.send_json({"type": "status", "state": "speaking"})

            for idx in range(len(result.visual_plan.steps)):
                await asyncio.sleep(0.03)
                packet = await build_sync_cue_packet(
                    step_idx=idx,
                    plan=result.visual_plan,
                    language=result.detected_language,
                    settings=settings,
                    include_audio=include_audio,
                )
                await websocket.send_json(packet)

            await websocket.send_json(
                {
                    "type": "check_question",
                    "check_question": result.check_question,
                    "expected_concepts": result.expected_concepts,
                }
            )
            await websocket.send_json({"type": "done", "session_id": result.session_id})
        except asyncio.CancelledError:
            await websocket.send_json({"type": "interrupted", "reason": "barge_in"})
            raise
        except Exception as exc:
            logger.warning("WebSocket tutor turn failed: %s", type(exc).__name__)
            await websocket.send_json(
                {
                    "type": "error",
                    "message": str(getattr(exc, "message", "Unable to process tutoring request.")),
                }
            )

    try:
        while True:
            raw_text = await websocket.receive_text()
            if len(raw_text.encode("utf-8")) > 65536:
                await websocket.send_json({"type": "error", "message": "Message payload too large."})
                continue

            try:
                payload = json.loads(raw_text)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "message": "Invalid JSON message."})
                continue

            msg_type = payload.get("type")
            if msg_type in ("barge_in", "cancel_turn"):
                await cancel_active_turn()
                await websocket.send_json({"type": "status", "state": "listening"})
                continue

            if msg_type in ("ask", "followup"):
                await cancel_active_turn()
                active_turn_task = asyncio.create_task(stream_lesson_turn(msg_type, dict(payload.get("data", {}))))
                continue

            if msg_type == "ping":
                await websocket.send_json({"type": "pong"})
                continue

            await websocket.send_json({"type": "error", "message": f"Unsupported event type '{msg_type}'."})
    except WebSocketDisconnect:
        await cancel_active_turn()
