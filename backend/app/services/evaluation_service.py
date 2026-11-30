from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import ForbiddenError, NotFoundError
from app.curriculum.ncert_catalog import TOPIC_BY_SLUG
from app.db.models import LearningSession, LessonMessage, Student
from app.providers.llm_provider import generate_structured_json
from app.schemas.teaching import EvaluateAnswerRequest, EvaluateAnswerResponse, VisualPlan
from app.schemas.voice import LanguageCode
from app.services.dynamic_concept_synthesizer import synthesize_dynamic_lesson
from app.services.history_service import record_topic_study
from app.services.language_service import detect_language
from app.services.learning_memory_service import load_learner_context
from app.services.question_understanding_service import CONFUSION_PATTERNS, understand_question
from app.services.safety_service import sanitize_ai_output, validate_student_input
from app.services.visual_planning_service import build_dynamic_visual_plan, build_visual_plan

CONCEPT_SYNONYMS: Dict[str, List[str]] = {
    "sunlight": ["sunlight", "sun", "light", "dhoop", "roshni", "सूर्य", "प्रकाश"],
    "water": ["water", "h2o", "paani", "jal", "पानी", "जल"],
    "carbon dioxide": ["carbon dioxide", "co2", "कार्बन डाइऑक्साइड"],
    "oxygen": ["oxygen", "o2", "ऑक्सीजन"],
    "4/8": ["4/8", "four by eight", "four eighths", "4 by 8"],
    "1/2": ["1/2", "half", "aadha", "आधा"],
    "half": ["half", "1/2", "aadha", "आधा"],
    "equal": ["equal", "equivalent", "barabar", "तुल्य", "बराबर", "same"],
    "same": ["same", "equal", "unchanged", "barabar", "समान", "बराबर"],
    "condensation": ["condensation", "condense", "sanghanan", "संघनन"],
    "cool": ["cool", "cold", "thanda", "ठंडी", "ठंडा"],
    "clouds": ["cloud", "clouds", "badal", "बादल"],
    "droplets": ["droplet", "droplets", "drops", "boond", "बूँद"],
    "no": ["no", "not", "nahi", "nahin", "won't", "cannot", "नहीं"],
    "open": ["open", "khula", "off", "खुला"],
    "broken": ["broken", "break", "toot", "gap", "कट", "टूटा"],
    "incomplete": ["incomplete", "adhura", "अधूरा"],
    "gap": ["gap", "space", "disconnected"],
    "earth": ["earth", "prithvi", "dharti", "पृथ्वी", "center", "centre", "केंद्र"],
    "center": ["center", "centre", "kendra", "beech", "केंद्र"],
    "gravity": ["gravity", "gravitational", "gurutvakarshan", "गुरुत्वाकर्षण"],
    "sun": ["sun", "suraj", "surya", "सूर्य"],
    "lungs": ["lung", "lungs", "phephde", "फेफड़े", "फेफड़ों", "pulmonary"],
    "phephde": ["lungs", "lung", "phephde", "फेफड़े"],
    "between": ["between", "beech", "opposite", "बीच"],
    "loss": ["loss", "waste", "heat", "nuksan", "कम", "बचाने"],
    "heat": ["heat", "garam", "loss", "ऊष्मा"],
    "dispersion": ["dispersion", "split", "refraction", "bant", "विक्षेपण", "अपवर्तन"],
    "violet": ["violet", "purple", "baingani", "बैंगनी"],
    "stone": ["stone", "rock", "load", "heavy", "पत्थर", "भार"],
    "load": ["load", "stone", "weight", "bhar", "भार"],
    "decrease": ["decrease", "less", "lower", "kam", "ghat", "1/6", "कम", "घटेगा"],
    "both sides": ["both", "dono", "right", "समान"],
    "subtract 5": ["subtract 5", "minus 5", "- 5", "5 ghata", "5 कम"],
    "thrust": ["thrust", "push", "upward", "force", "reaction", "थ्रस्ट", "बल"],
    "reaction": ["reaction", "third law", "opposite", "प्रतिक्रिया"],
}


async def _try_llm_evaluation(
    settings: Settings,
    topic_title: str,
    question: str,
    answer: str,
    expected: List[str],
    language: LanguageCode,
) -> Optional[Dict[str, Any]]:
    system_prompt = (
        "You are Shiksha AI evaluating a Class 6-8 student's answer Socratic-style. "
        f"Respond warmly in language '{language}'. Return JSON with keys: "
        'understood_concepts (list), missing_concepts (list), understanding_score (0..1 float), '
        'feedback_text (string), encouragement (string), next_hint (string or null), is_confused (bool).'
    )
    user_prompt = (
        f"Topic: {topic_title}\n"
        f"Question asked: {question}\n"
        f"Expected key concepts: {expected}\n"
        f"Student answer: {answer}"
    )
    parsed, _ = await generate_structured_json(
        settings=settings,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.2,
        max_retries=0,
    )
    return parsed


def _derive_hint(
    topic_title: str,
    missing: List[str],
    language: LanguageCode,
    predef_hint: Optional[str] = None,
) -> str:
    if predef_hint:
        return predef_hint
    missing_text = ", ".join(missing[:3]) if missing else topic_title
    return {
        "en": f"Let's look closely at {missing_text} in {topic_title}—watch the highlighted visual step again and connect the cause to its effect!",
        "hi": f"आइए '{topic_title}' में {missing_text} पर फिर से ध्यान दें—चित्र का हाइलाइट किया गया भाग देखें!",
        "hinglish": f"Chalo '{topic_title}' mein {missing_text} ko ek simple example se phir dekhte hain—stage par highlighted part check karo!",
    }[language]


async def _build_reframe_visual(
    db: AsyncSession,
    student: Student,
    session_obj: LearningSession,
    language: LanguageCode,
    settings: Settings,
) -> Optional[VisualPlan]:
    predef = TOPIC_BY_SLUG.get(session_obj.topic_slug)
    if predef is not None:
        return build_visual_plan(predef, language=language, use_alternate=True)

    msg_res = await db.execute(
        select(LessonMessage)
        .where(
            LessonMessage.session_id == session_obj.id,
            LessonMessage.role == "student",
        )
        .order_by(desc(LessonMessage.created_at))
        .limit(1)
    )
    last_q_msg = msg_res.scalar_one_or_none()
    source_q = last_q_msg.content if last_q_msg else session_obj.topic_title
    learner_ctx = await load_learner_context(db, student, session_id=session_obj.id)
    analysis = await understand_question(
        question=source_q,
        settings=settings,
        learner_ctx=learner_ctx,
        class_level_override=session_obj.class_level,
        subject_hint=session_obj.subject,
        language_override=language,
    )
    lesson_data = synthesize_dynamic_lesson(source_q, analysis, simplify=True)
    return build_dynamic_visual_plan(lesson_data)


async def evaluate_student_answer(
    db: AsyncSession,
    student: Student,
    payload: EvaluateAnswerRequest,
    settings: Settings,
) -> EvaluateAnswerResponse:
    safe_answer = validate_student_input(payload.student_answer)
    res = await db.execute(select(LearningSession).where(LearningSession.id == payload.session_id))
    session_obj = res.scalar_one_or_none()
    if session_obj is None:
        raise NotFoundError("Learning session not found.")
    if session_obj.student_id != student.id:
        raise ForbiddenError("Cannot evaluate an answer for another student's session.")

    predef = TOPIC_BY_SLUG.get(payload.topic_slug)
    topic_title = predef.title if predef else session_obj.topic_title
    subject = predef.subject if predef else session_obj.subject
    expected = list(payload.expected_concepts or (predef.expected_concepts if predef else []))
    if not expected:
        expected = [w.lower() for w in re.findall(r"[a-zA-Z]{4,}", topic_title)[:4]] or ["concept"]

    lang_info = detect_language(
        safe_answer,
        explicit_hint=payload.preferred_language or session_obj.language,  # type: ignore[arg-type]
    )
    language: LanguageCode = lang_info.language

    if CONFUSION_PATTERNS.search(safe_answer):
        alt_plan = await _build_reframe_visual(db, student, session_obj, language, settings)
        msg_text = {
            "en": f"Totally okay! Let's explain {topic_title} with a simpler everyday example and a fresh visual view.",
            "hi": f"कोई बात नहीं! आइए '{topic_title}' को एक बिल्कुल आसान उदाहरण और नए चित्र से समझते हैं।",
            "hinglish": f"Koi baat nahi! Chalo '{topic_title}' ko bilkul simple everyday example aur naye visual se samajhte hain.",
        }[language]
        db.add(LessonMessage(session_id=session_obj.id, role="student", content=safe_answer, language=language))
        db.add(LessonMessage(session_id=session_obj.id, role="evaluation", content=msg_text, language=language))
        await db.commit()
        return EvaluateAnswerResponse(
            session_id=session_obj.id,
            is_correct=False,
            understanding_score=0.2,
            understood_concepts=[],
            missing_concepts=expected[:3],
            feedback_text=msg_text,
            encouragement={
                "en": "Asking when stuck is how great learners grow!",
                "hi": "जब समझ न आए तो पूछना सबसे अच्छी आदत है!",
                "hinglish": "Jab samajh na aaye toh poochna sabse best habit hai!",
            }[language],
            next_hint=_derive_hint(topic_title, expected, language, predef.simple_explanation[language] if predef else None),
            suggest_another_visual=True,
            alternate_visual_plan=alt_plan,
        )

    llm_eval = await _try_llm_evaluation(
        settings=settings,
        topic_title=topic_title,
        question=payload.question_asked,
        answer=safe_answer,
        expected=expected,
        language=language,
    )

    if llm_eval and isinstance(llm_eval.get("understanding_score"), (int, float)):
        score = max(0.0, min(1.0, float(llm_eval["understanding_score"])))
        understood = [str(x) for x in llm_eval.get("understood_concepts", [])]
        missing = [str(x) for x in llm_eval.get("missing_concepts", [])]
        feedback_text = sanitize_ai_output(str(llm_eval.get("feedback_text", "")))
        encouragement = sanitize_ai_output(str(llm_eval.get("encouragement", "Great effort!")))
        next_hint = sanitize_ai_output(str(llm_eval["next_hint"])) if llm_eval.get("next_hint") else None
    else:
        lower = safe_answer.lower()
        understood = []
        missing = []
        for concept in expected:
            synonyms = CONCEPT_SYNONYMS.get(concept.lower(), [concept.lower()])
            if any(syn in lower for syn in synonyms):
                understood.append(concept)
            else:
                missing.append(concept)

        score = round(len(understood) / max(1, len(expected)), 2)
        if score >= 0.75:
            encouragement = {
                "en": "Shabaash! Excellent understanding!",
                "hi": "शाबाश! बहुत बढ़िया समझ दिखाई आपने!",
                "hinglish": "Shabaash! Bahut badhiya samajh dikhaya aapne!",
            }[language]
            feedback_text = {
                "en": f"You correctly identified {', '.join(understood)}. You've mastered the core idea!",
                "hi": f"आपने {', '.join(understood)} को बिल्कुल सही पहचाना!",
                "hinglish": f"Aapne {', '.join(understood)} bilkul sahi bataya! Concept clear ho gaya.",
            }[language]
            next_hint = None
        elif score > 0:
            encouragement = {
                "en": "Good start! You're almost there.",
                "hi": "अच्छी शुरुआत! आप बिल्कुल करीब हैं।",
                "hinglish": "Acchi shuruat! Aap bilkul close ho.",
            }[language]
            feedback_text = {
                "en": f"You got {', '.join(understood)} right! Try adding: {', '.join(missing)}.",
                "hi": f"आपने {', '.join(understood)} सही बताया, बस {', '.join(missing)} को भी जोड़िए।",
                "hinglish": f"Aapne {', '.join(understood)} sahi bataya! Bas {', '.join(missing)} bhi add karo.",
            }[language]
            next_hint = _derive_hint(
                topic_title,
                missing,
                language,
                predef.simple_explanation[language] if predef else None,
            )
        else:
            encouragement = {
                "en": "No worries—every scientist learns by trying!",
                "hi": "कोई बात नहीं—कोशिश करने से ही हम सीखते हैं!",
                "hinglish": "Koi baat nahi—try karne se hi hum seekhte hain!",
            }[language]
            feedback_text = {
                "en": f"Let's review the key parts: {', '.join(missing)}. Watch the simplified visual step once more!",
                "hi": f"आइए मुख्य बिंदु दोहराएँ: {', '.join(missing)}। चलिए एक सरल चित्र से समझते हैं!",
                "hinglish": f"Chalo key points revise karte hain: {', '.join(missing)}. Ek simple visual dekhte hain!",
            }[language]
            next_hint = _derive_hint(
                topic_title,
                missing,
                language,
                predef.simple_explanation[language] if predef else None,
            )

    is_correct = score >= 0.65
    suggest_another_visual = score < 0.5
    alternate_visual = (
        await _build_reframe_visual(db, student, session_obj, language, settings)
        if suggest_another_visual
        else None
    )

    session_obj.understanding_score = score
    db.add(LessonMessage(session_id=session_obj.id, role="student", content=safe_answer, language=language))
    db.add(LessonMessage(session_id=session_obj.id, role="evaluation", content=feedback_text, language=language))

    await record_topic_study(
        db=db,
        student_id=student.id,
        subject=subject,
        topic_slug=session_obj.topic_slug,
        topic_title=topic_title,
        class_level=session_obj.class_level,
        understanding_score=score,
    )
    await db.commit()

    return EvaluateAnswerResponse(
        session_id=session_obj.id,
        is_correct=is_correct,
        understanding_score=score,
        understood_concepts=understood,
        missing_concepts=missing,
        feedback_text=feedback_text,
        encouragement=encouragement,
        next_hint=next_hint,
        suggest_another_visual=suggest_another_visual,
        alternate_visual_plan=alternate_visual,
    )
