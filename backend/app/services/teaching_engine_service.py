from __future__ import annotations

import re
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import ForbiddenError, NotFoundError
from app.curriculum.ncert_catalog import TOPIC_BY_SLUG
from app.db.models import LearningSession, LessonMessage, Student
from app.schemas.teaching import AskRequest, FollowUpRequest, QuestionUnderstandingResult, TeachingResponse
from app.schemas.voice import LanguageCode
from app.services.explanation_generator_service import generate_lesson_payload
from app.services.history_service import record_topic_study
from app.services.learning_memory_service import load_learner_context
from app.services.question_understanding_service import match_exact_predefined_topic, understand_question
from app.services.safety_service import sanitize_ai_output, validate_student_input
from app.services.visual_planning_service import build_dynamic_visual_plan, build_visual_plan


async def _find_last_student_question(db: AsyncSession, session_id: str) -> Optional[str]:
    res = await db.execute(
        select(LessonMessage)
        .where(
            LessonMessage.session_id == session_id,
            LessonMessage.role == "student",
        )
        .order_by(LessonMessage.created_at.desc())
        .limit(1)
    )
    msg = res.scalar_one_or_none()
    return msg.content if msg else None


async def orchestrate_ask(
    db: AsyncSession,
    student: Student,
    payload: AskRequest,
    settings: Settings,
) -> TeachingResponse:
    """10-step Dynamic AI Visual Teacher pipeline for any open-ended educational question."""
    safe_question = validate_student_input(payload.question)
    learner_ctx = await load_learner_context(db, student, session_id=payload.session_id)

    analysis = await understand_question(
        question=safe_question,
        settings=settings,
        learner_ctx=learner_ctx,
        class_level_override=payload.class_level,
        subject_hint=payload.subject,
        language_override=payload.preferred_language,
    )

    # If the student says "I don't understand" as a follow-up question inside an active session,
    # anchor onto the active session topic and switch teaching strategy!
    effective_question = safe_question
    strategy = "direct"
    if analysis.is_confusion_signal and learner_ctx.last_topic_title and payload.session_id:
        last_q = await _find_last_student_question(db, payload.session_id)
        effective_question = last_q or learner_ctx.last_topic_title
        strategy = "simplified"
        analysis = await understand_question(
            question=effective_question,
            settings=settings,
            learner_ctx=learner_ctx,
            class_level_override=payload.class_level,
            subject_hint=payload.subject,
            language_override=analysis.language,
        )
        analysis = analysis.model_copy(update={"is_confusion_signal": True, "difficulty_level": "foundation"})

    predef = match_exact_predefined_topic(effective_question) if analysis.is_predefined_topic else None

    lesson_data, provider_used = await generate_lesson_payload(
        question=effective_question,
        analysis=analysis,
        learner_ctx=learner_ctx,
        settings=settings,
        predefined_topic=predef,
        strategy=strategy,
    )

    if predef is not None and analysis.is_predefined_topic:
        llm_steps = lesson_data.get("steps") if provider_used != "shiksha_dynamic_engine" else None
        visual_plan = build_visual_plan(
            predef,
            language=analysis.language,
            use_alternate=bool(lesson_data.get("use_alternate", False)),
            llm_steps=llm_steps,
        )
        topic_slug = predef.slug
        topic_title = predef.title
        subject = predef.subject
    else:
        visual_plan = build_dynamic_visual_plan(lesson_data)
        topic_slug = str(lesson_data.get("topic_slug") or re.sub(r"[^a-z0-9]+", "-", analysis.topic.lower()).strip("-") or "dynamic-topic")[:120]
        topic_title = visual_plan.title
        subject = analysis.subject

    summary_text = sanitize_ai_output(str(lesson_data.get("summary_text") or visual_plan.subtitle))
    check_question = sanitize_ai_output(str(lesson_data.get("check_question") or "Can you explain one key idea from this lesson in your own words?"))
    expected_concepts = [str(c).lower() for c in (lesson_data.get("expected_concepts") or ["concept"])][:6]
    narration_text = " ".join(step.narration_segment for step in visual_plan.steps)

    # Create or reuse session owned by authenticated student
    session_obj: Optional[LearningSession] = None
    if payload.session_id:
        res = await db.execute(select(LearningSession).where(LearningSession.id == payload.session_id))
        existing_session = res.scalar_one_or_none()
        if existing_session is not None:
            if existing_session.student_id != student.id:
                raise ForbiddenError("Cannot access another student's learning session.")
            session_obj = existing_session

    if session_obj is None:
        session_obj = LearningSession(
            student_id=student.id,
            subject=subject,
            topic_slug=topic_slug,
            topic_title=topic_title,
            class_level=analysis.class_level,
            language=analysis.language,
            visual_component=visual_plan.component,
        )
        db.add(session_obj)
        await db.flush()
    else:
        session_obj.subject = subject
        session_obj.topic_slug = topic_slug
        session_obj.topic_title = topic_title
        session_obj.class_level = analysis.class_level
        session_obj.language = analysis.language
        session_obj.visual_component = visual_plan.component

    db.add(
        LessonMessage(
            session_id=session_obj.id,
            role="student",
            content=safe_question,
            language=analysis.language,
        )
    )
    db.add(
        LessonMessage(
            session_id=session_obj.id,
            role="teacher",
            content=f"{summary_text}\n\n{check_question}",
            language=analysis.language,
            visual_plan=visual_plan.model_dump(),
        )
    )

    await record_topic_study(
        db=db,
        student_id=student.id,
        subject=subject,
        topic_slug=topic_slug,
        topic_title=topic_title,
        class_level=analysis.class_level,
    )
    await db.commit()

    return TeachingResponse(
        session_id=session_obj.id,
        topic_slug=topic_slug,
        topic_title=topic_title,
        subject=subject,
        class_level=analysis.class_level,
        difficulty_level=analysis.difficulty_level,
        detected_language=analysis.language,
        summary_text=summary_text,
        narration_text=narration_text,
        visual_plan=visual_plan,
        check_question=check_question,
        expected_concepts=expected_concepts,
        provider=provider_used,
        question_analysis=analysis,
        tutor_strategy="analogy_simplified" if strategy == "simplified" else "dynamic_visual",
    )


async def orchestrate_followup(
    db: AsyncSession,
    student: Student,
    payload: FollowUpRequest,
    settings: Settings,
) -> TeachingResponse:
    """Adapt an active lesson dynamically (simpler analogy, Hindi, real-life example, alternate visual)."""
    res = await db.execute(select(LearningSession).where(LearningSession.id == payload.session_id))
    session_obj = res.scalar_one_or_none()
    if session_obj is None:
        raise NotFoundError("Learning session not found.")
    if session_obj.student_id != student.id:
        raise ForbiddenError("Cannot access another student's learning session.")

    learner_ctx = await load_learner_context(db, student, session_id=session_obj.id)
    language: LanguageCode = (
        "hi"
        if payload.action == "hindi"
        else (payload.preferred_language or session_obj.language)  # type: ignore[assignment]
    )

    slug = payload.topic_slug or session_obj.topic_slug
    predef = TOPIC_BY_SLUG.get(slug)
    last_q = await _find_last_student_question(db, session_obj.id) or session_obj.topic_title

    strategy_map = {
        "simple": "simplified",
        "dont_understand": "simplified",
        "hindi": "hindi",
        "example": "example",
        "another_animation": "alternate_visual",
        "step_by_step": "direct",
    }
    strategy = strategy_map.get(payload.action, "direct")
    simplify = strategy in ("simplified", "alternate_visual")

    if predef is not None:
        analysis = QuestionUnderstandingResult(
            subject=predef.subject,
            topic=predef.title,
            subtopic=predef.slug,
            class_level=session_obj.class_level,
            difficulty_level="foundation" if simplify else "core",
            language=language,
            teaching_objective=f"Adapt explanation for {predef.title} ({payload.action}).",
            required_visualization_type="animated_diagram",
            is_confusion_signal=simplify,
            is_predefined_topic=True,
        )
        lesson_data, provider_used = await generate_lesson_payload(
            question=last_q,
            analysis=analysis,
            learner_ctx=learner_ctx,
            settings=settings,
            predefined_topic=predef,
            strategy=strategy,
        )
        llm_steps = lesson_data.get("steps") if provider_used != "shiksha_dynamic_engine" else None
        visual_plan = build_visual_plan(
            predef,
            language=language,
            use_alternate=(payload.action == "another_animation"),
            llm_steps=llm_steps,
        )
        topic_slug = predef.slug
        topic_title = predef.title
        subject = predef.subject
        expected_concepts = list(predef.expected_concepts)
    else:
        analysis = await understand_question(
            question=last_q,
            settings=settings,
            learner_ctx=learner_ctx,
            class_level_override=session_obj.class_level,
            subject_hint=session_obj.subject,
            language_override=language,
        )
        if simplify:
            analysis = analysis.model_copy(update={"difficulty_level": "foundation", "is_confusion_signal": True})
        lesson_data, provider_used = await generate_lesson_payload(
            question=last_q,
            analysis=analysis,
            learner_ctx=learner_ctx,
            settings=settings,
            predefined_topic=None,
            strategy=strategy,
        )
        visual_plan = build_dynamic_visual_plan(lesson_data)
        topic_slug = session_obj.topic_slug
        topic_title = visual_plan.title
        subject = session_obj.subject
        expected_concepts = [str(c).lower() for c in (lesson_data.get("expected_concepts") or ["concept"])][:6]

    summary_text = sanitize_ai_output(str(lesson_data.get("summary_text") or visual_plan.subtitle))
    check_question = sanitize_ai_output(str(lesson_data.get("check_question") or "How would you explain this in one sentence?"))
    narration_text = (
        f"{summary_text} " + " ".join(s.narration_segment for s in visual_plan.steps)
        if payload.action in ("simple", "dont_understand", "example")
        else " ".join(s.narration_segment for s in visual_plan.steps)
    )

    session_obj.language = language
    session_obj.visual_component = visual_plan.component
    db.add(
        LessonMessage(
            session_id=session_obj.id,
            role="teacher",
            content=f"[{payload.action}] {summary_text}",
            language=language,
            visual_plan=visual_plan.model_dump(),
        )
    )
    await db.commit()

    return TeachingResponse(
        session_id=session_obj.id,
        topic_slug=topic_slug,
        topic_title=topic_title,
        subject=subject,
        class_level=session_obj.class_level,
        difficulty_level="foundation" if simplify else analysis.difficulty_level,
        detected_language=language,
        summary_text=summary_text,
        narration_text=narration_text,
        visual_plan=visual_plan,
        check_question=check_question,
        expected_concepts=expected_concepts,
        provider=provider_used,
        question_analysis=analysis,
        tutor_strategy=strategy,
    )
