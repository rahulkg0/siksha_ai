from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Dict, List

from sqlalchemy.ext.asyncio import AsyncSession

from app.curriculum.ncert_catalog import TOPIC_BY_SLUG, TOPICS, CurriculumTopic, find_matching_topic
from app.db.models import QuizAttempt, Student
from app.schemas.quiz import (
    QuizGenerateRequest,
    QuizGenerateResponse,
    QuizQuestionPublic,
    QuizQuestionReview,
    QuizSubmitRequest,
    QuizSubmitResponse,
)
from app.services.history_service import record_quiz_result


@dataclass(frozen=True)
class DynamicQuizItem:
    id: str
    concept_tag: str
    correct_index: int
    prompt: str
    options: List[str]
    hint: str
    explanation: str


DYNAMIC_TOPIC_QUIZ_BANKS: Dict[str, List[DynamicQuizItem]] = {
    "human-heart-circulation": [
        DynamicQuizItem(
            id="dyn-heart-1",
            concept_tag="lungs_oxygen",
            correct_index=2,
            prompt="Where does oxygen-poor blood go from the Right Heart to pick up fresh oxygen?",
            options=["Stomach", "Kidneys", "Lungs", "Brain"],
            hint="Think about which organs bring fresh air into your body!",
            explanation="The Right Ventricle pumps deoxygenated blood through the pulmonary artery directly to the Lungs.",
        ),
        DynamicQuizItem(
            id="dyn-heart-2",
            concept_tag="heart_valves",
            correct_index=1,
            prompt="What do valves inside the heart prevent?",
            options=["Oxygen absorption", "Backward flow of blood", "Heartbeat rhythm", "Red blood cell creation"],
            hint="Think of one-way doors!",
            explanation="Heart valves act like one-way doors so blood flows forward and never leaks backward.",
        ),
        DynamicQuizItem(
            id="dyn-heart-3",
            concept_tag="left_ventricle",
            correct_index=0,
            prompt="Which chamber pumps oxygen-rich blood through the Aorta to the whole body?",
            options=["Left Ventricle", "Right Atrium", "Pulmonary Vein", "Right Ventricle"],
            hint="This chamber has the thickest muscular wall.",
            explanation="The Left Ventricle pumps oxygenated blood through the Aorta to all organs.",
        ),
    ],
    "moon-phases-3d": [
        DynamicQuizItem(
            id="dyn-moon-1",
            concept_tag="moon_reflection",
            correct_index=1,
            prompt="Why does the Moon shine brightly in the night sky?",
            options=["It burns hydrogen like a star", "It reflects sunlight", "Earth lights it up", "Ocean glow"],
            hint="Only stars make their own light!",
            explanation="The Moon reflects light coming from the Sun.",
        ),
        DynamicQuizItem(
            id="dyn-moon-2",
            concept_tag="full_moon",
            correct_index=2,
            prompt="About how many days does one complete cycle of Moon phases take?",
            options=["7 days", "14 days", "29.5 days", "365 days"],
            hint="Think of the length of about one lunar month.",
            explanation="It takes roughly 29.5 days from one New Moon to the next.",
        ),
    ],
    "gravity-earth-pull": [
        DynamicQuizItem(
            id="dyn-grav-1",
            concept_tag="gravity_direction",
            correct_index=1,
            prompt="In which direction does Earth's gravity always pull objects?",
            options=["Northward", "Toward the center of the Earth", "Upward", "Eastward"],
            hint="No matter where you stand on Earth, 'down' points the same way!",
            explanation="Gravity pulls every object radially inward toward the center of the Earth.",
        ),
        DynamicQuizItem(
            id="dyn-grav-2",
            concept_tag="acceleration_g",
            correct_index=0,
            prompt="Near Earth's surface (neglecting air resistance), at what rate do objects accelerate downward?",
            options=["9.8 m/s²", "1.6 m/s²", "98 m/s²", "0 m/s²"],
            hint="Standard Earth gravity constant g is just under 10!",
            explanation="All freely falling objects accelerate at g ≈ 9.8 m/s² near Earth.",
        ),
    ],
    "mass-vs-weight-comparison": [
        DynamicQuizItem(
            id="dyn-mw-1",
            concept_tag="mass_constant",
            correct_index=0,
            prompt="If a student's mass is 40 kg on Earth, what is their mass on the Moon?",
            options=["40 kg", "6.6 kg", "40 N", "0 kg"],
            hint="Does the amount of matter inside you change when you travel?",
            explanation="Mass measures matter in kg and remains constant everywhere in the universe!",
        ),
        DynamicQuizItem(
            id="dyn-mw-2",
            concept_tag="weight_newton",
            correct_index=2,
            prompt="What is the SI unit of Weight?",
            options=["Kilogram (kg)", "Meter (m)", "Newton (N)", "Liter (L)"],
            hint="Weight is a gravitational force (W = m × g).",
            explanation="Because weight is a force, it is measured in Newtons (N).",
        ),
    ],
    "rocket-launch-newton": [
        DynamicQuizItem(
            id="dyn-rocket-1",
            concept_tag="newtons_third_law",
            correct_index=2,
            prompt="Which scientific law explains why a rocket moves upward as exhaust gas shoots downward?",
            options=["Law of Reflection", "Ohm's Law", "Newton's Third Law of Motion", "Boyle's Law"],
            hint="Every action has an equal and opposite reaction!",
            explanation="Newton's Third Law states that pushing exhaust downward creates an equal upward thrust on the rocket.",
        ),
        DynamicQuizItem(
            id="dyn-rocket-2",
            concept_tag="thrust_vs_gravity",
            correct_index=1,
            prompt="For a rocket to lift off from the launchpad, upward Thrust must be greater than which force?",
            options=["Friction only", "Earth's Gravity (Weight)", "Magnetism", "Sound waves"],
            hint="What force pulls everything down toward Earth's center?",
            explanation="Lift-off happens when upward Thrust exceeds downward Weight caused by Earth's gravity.",
        ),
    ],
}


def _resolve_topic(topic_slug: str | None, subject: str, class_level: int) -> CurriculumTopic:
    if topic_slug and topic_slug in TOPIC_BY_SLUG:
        return TOPIC_BY_SLUG[topic_slug]
    return find_matching_topic(subject, subject_hint=subject, class_level=class_level)


def generate_quiz(payload: QuizGenerateRequest) -> QuizGenerateResponse:
    lang = payload.language
    questions: List[QuizQuestionPublic] = []

    if payload.topic_slug and payload.topic_slug in DYNAMIC_TOPIC_QUIZ_BANKS:
        dyn_items = DYNAMIC_TOPIC_QUIZ_BANKS[payload.topic_slug]
        for item in dyn_items[: payload.num_questions]:
            questions.append(
                QuizQuestionPublic(
                    id=item.id,
                    prompt=item.prompt,
                    options=list(item.options),
                    hint=item.hint,
                    concept_tag=item.concept_tag,
                )
            )
        subject_out = payload.subject or "Science"
        title_out = payload.topic_slug.replace("-", " ").title()
        slug_out = payload.topic_slug
    else:
        topic = _resolve_topic(payload.topic_slug, payload.subject, payload.class_level)
        for q in topic.quiz[: payload.num_questions]:
            questions.append(
                QuizQuestionPublic(
                    id=q.id,
                    prompt=q.prompt.get(lang) or q.prompt["en"],
                    options=list(q.options.get(lang) or q.options["en"]),
                    hint=q.hint.get(lang) or q.hint["en"],
                    concept_tag=q.concept_tag,
                )
            )
        subject_out = topic.subject
        title_out = topic.title
        slug_out = topic.slug

    # Pad if requested count exceeds topic bank
    if len(questions) < payload.num_questions:
        for extra_topic in TOPICS:
            if extra_topic.slug == slug_out:
                continue
            for q in extra_topic.quiz:
                if len(questions) >= payload.num_questions:
                    break
                questions.append(
                    QuizQuestionPublic(
                        id=q.id,
                        prompt=q.prompt.get(lang) or q.prompt["en"],
                        options=list(q.options.get(lang) or q.options["en"]),
                        hint=q.hint.get(lang) or q.hint["en"],
                        concept_tag=q.concept_tag,
                    )
                )

    return QuizGenerateResponse(
        quiz_id=str(uuid.uuid4()),
        subject=subject_out,
        topic_slug=slug_out,
        topic_title=title_out,
        class_level=payload.class_level,
        language=lang,
        questions=questions,
    )


async def submit_quiz(
    db: AsyncSession,
    student: Student,
    payload: QuizSubmitRequest,
) -> QuizSubmitResponse:
    lang = payload.language
    all_curated = {q.id: q for t in TOPICS for q in t.quiz}
    all_dynamic = {item.id: item for items in DYNAMIC_TOPIC_QUIZ_BANKS.values() for item in items}

    review: List[QuizQuestionReview] = []
    correct_count = 0

    for qid, selected_idx in payload.answers.items():
        cur_tmpl = all_curated.get(qid)
        if cur_tmpl is not None:
            is_ok = selected_idx == cur_tmpl.correct_index
            if is_ok:
                correct_count += 1
            review.append(
                QuizQuestionReview(
                    question_id=qid,
                    prompt=cur_tmpl.prompt.get(lang) or cur_tmpl.prompt["en"],
                    selected_index=selected_idx,
                    correct_index=cur_tmpl.correct_index,
                    is_correct=is_ok,
                    explanation=cur_tmpl.explanation.get(lang) or cur_tmpl.explanation["en"],
                    concept_tag=cur_tmpl.concept_tag,
                )
            )
            continue

        dyn_tmpl = all_dynamic.get(qid)
        if dyn_tmpl is not None:
            is_ok = selected_idx == dyn_tmpl.correct_index
            if is_ok:
                correct_count += 1
            review.append(
                QuizQuestionReview(
                    question_id=qid,
                    prompt=dyn_tmpl.prompt,
                    selected_index=selected_idx,
                    correct_index=dyn_tmpl.correct_index,
                    is_correct=is_ok,
                    explanation=dyn_tmpl.explanation,
                    concept_tag=dyn_tmpl.concept_tag,
                )
            )

    total = max(1, len(review))
    percentage = round((correct_count / total) * 100.0, 1)

    attempt = QuizAttempt(
        student_id=student.id,
        subject=payload.subject,
        topic_slug=payload.topic_slug,
        topic_title=payload.topic_title,
        class_level=payload.class_level,
        score=correct_count,
        total_questions=total,
        percentage=percentage,
        answers_detail=[r.model_dump() for r in review],
    )
    db.add(attempt)
    await db.flush()

    progress = await record_quiz_result(
        db=db,
        student_id=student.id,
        subject=payload.subject,
        topic_slug=payload.topic_slug,
        topic_title=payload.topic_title,
        class_level=payload.class_level,
        quiz_percentage=percentage,
    )
    await db.commit()
    await db.refresh(attempt)

    if percentage >= 75:
        feedback_summary = {
            "en": f"Awesome work! You scored {correct_count}/{total} ({percentage}%). Strong grasp of {payload.topic_title}!",
            "hi": f"शानदार प्रदर्शन! आपने {correct_count}/{total} ({percentage}%) अंक प्राप्त किए।",
            "hinglish": f"Awesome! Aapne {correct_count}/{total} ({percentage}%) score kiya—concept bahut strong hai!",
        }[lang]
    else:
        feedback_summary = {
            "en": f"Good effort! You scored {correct_count}/{total} ({percentage}%). Review the explanations below and replay the visual lesson!",
            "hi": f"अच्छा प्रयास! आपने {correct_count}/{total} ({percentage}%) अंक पाए। नीचे दिए गए उत्तर समझें और एनीमेशन दोबारा देखें!",
            "hinglish": f"Accha try! Score {correct_count}/{total} ({percentage}%). Neeche explanations padho aur animation phir se dekho!",
        }[lang]

    return QuizSubmitResponse(
        attempt_id=attempt.id,
        score=correct_count,
        total_questions=total,
        percentage=percentage,
        feedback_summary=feedback_summary,
        mastery_score=progress.mastery_score,
        review=review,
        created_at=attempt.created_at,
    )
