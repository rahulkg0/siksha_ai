from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from app.core.config import Settings
from app.curriculum.ncert_catalog import CurriculumTopic
from app.providers.llm_provider import generate_structured_json
from app.schemas.teaching import QuestionUnderstandingResult
from app.schemas.voice import LanguageCode
from app.services.dynamic_concept_synthesizer import synthesize_dynamic_lesson
from app.services.learning_memory_service import LearnerContext
from app.services.safety_service import sanitize_ai_output


def _build_dynamic_system_prompt(
    analysis: QuestionUnderstandingResult,
    learner_ctx: LearnerContext,
    strategy: str,
) -> str:
    lang_desc = {
        "en": "warm, conversational Indian English",
        "hi": "natural spoken Hindi (Devanagari script) mixed only with standard NCERT science/math terms",
        "hinglish": "conversational Hinglish (everyday spoken Hindi in Roman script mixed naturally with English NCERT terms)",
    }[analysis.language]

    strategy_instruction = {
        "direct": "Use clear visual cause-and-effect narration in short 2-3 sentence beats.",
        "simplified": (
            "The student said they did NOT understand or asked for a simpler explanation. "
            "DO NOT repeat earlier wording! Switch to a concrete everyday Indian analogy (like kitchen, cricket, bicycle, torch, or railway) "
            "and use simpler steps and a different visual angle."
        ),
        "example": "Teach through a vivid relatable Indian everyday real-life example.",
        "hindi": "Explain warmly in natural Hindi Devanagari script.",
        "alternate_visual": "Present an alternate visual structure or comparative angle to make the idea crystal clear.",
    }.get(strategy, "Teach visually step by step.")

    return (
        f"You are Shiksha AI, a warm human Class {analysis.class_level} teacher for Indian students aged 11-14.\n"
        f"Subject: {analysis.subject} | Topic: {analysis.topic} | Visual Type: {analysis.required_visualization_type}\n"
        f"Language: {lang_desc}. {strategy_instruction}\n"
        f"Student learning context: Strong areas={learner_ctx.strong_topics}; Weak areas={learner_ctx.weak_topics}.\n"
        "Break narration into short natural vocal beats (no dense robotic walls of text). "
        "Return ONLY valid JSON with keys:\n"
        '- "topic_title": concise lesson heading\n'
        '- "summary_text": 2-sentence overview\n'
        '- "component": one of ["dynamic_scene","math_dynamic","threejs_scene","comparative_board","timeline_map","labelled_illustration","photosynthesis","fraction_visualizer","water_cycle","electric_circuit","grammar_sentence","solar_system_3d"]\n'
        '- "renderer": "svg" | "threejs" | "d3_svg"\n'
        '- "visual_type": one of ["animated_diagram","step_by_step_illustration","2d_simulation","3d_scene","math_visualization","interactive_graph","timeline_map","comparative_demonstration","labelled_illustration"]\n'
        '- "subtitle": short caption of visual scene\n'
        '- "props": object (for threejs_scene include sceneMode: "moon_phases"|"solar_system"|"gravity_orbit"; for math_dynamic include mathMode: "equivalent_fractions"|"algebra"|"geometry"|"graph")\n'
        '- "scene_spec": {"backdrop":"sky"|"space"|"lab"|"bio"|"physics"|"earth"|"neutral", "formula_banner": string, '
        '"actors":[{"id":string,"label":string,"sublabel":string,"kind":"circle"|"box"|"sun"|"earth"|"moon"|"prism"|"heart_chamber"|"organ"|"station"|"bulb"|"battery"|"lever_beam"|"fulcrum"|"weight"|"wave"|"raindrop"|"molecule"|"badge","x":10-90,"y":15-85,"color":"#hex","unit":optional}], '
        '"flows":[{"id":string,"from_id":string,"to_id":string,"label":string,"color":"#hex","style":"arrow"|"dashed"|"particles"|"spectrum"|"current"|"force"}], '
        '"mode_data": object}\n'
        '- "steps": 3 to 5 steps, each with {"cue_id":"step-1", "title":string, "narration_segment":string, "display_text":string, "highlight_ids":[actor_or_flow_ids], "actions":[{"type":"show"|"animate"|"highlight"|"pulse"|"flow","target":id,"action":string}], "formula_or_key_term":string, "duration_hint_ms":3500-6500}\n'
        '- "check_question": 1 conceptual follow-up question to check student understanding\n'
        '- "expected_concepts": list of 3-5 lowercase key concept words expected in student answer.'
    )


async def generate_lesson_payload(
    question: str,
    analysis: QuestionUnderstandingResult,
    learner_ctx: LearnerContext,
    settings: Settings,
    predefined_topic: Optional[CurriculumTopic] = None,
    strategy: str = "direct",
) -> Tuple[Dict[str, Any], str]:
    """Generate dynamic structured lesson data from configured LLM or local pedagogical engine."""
    system_prompt = _build_dynamic_system_prompt(analysis, learner_ctx, strategy)
    history_note = "\n".join(learner_ctx.recent_turns[-4:]) if learner_ctx.recent_turns else "New topic"
    user_prompt = (
        f"Student question: {question}\n"
        f"Teaching objective: {analysis.teaching_objective}\n"
        f"Recent session turns:\n{history_note}"
    )

    llm_json, provider_used = await generate_structured_json(
        settings=settings,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.35 if strategy != "simplified" else 0.5,
    )

    simplify = strategy in ("simplified", "alternate_visual") or analysis.is_confusion_signal

    # Pure LLM-first generation when an external LLM responds with a complete dynamic plan
    if isinstance(llm_json, dict) and llm_json.get("steps") and not (predefined_topic and analysis.is_predefined_topic):
        llm_only = {
            "topic_slug": str(llm_json.get("topic_slug") or analysis.topic.lower().replace(" ", "-")[:80]),
            "topic_title": sanitize_ai_output(str(llm_json.get("topic_title") or analysis.topic)),
            "summary_text": sanitize_ai_output(str(llm_json.get("summary_text") or "")),
            "component": llm_json.get("component") or "dynamic_scene",
            "renderer": llm_json.get("renderer") or "svg",
            "visual_type": llm_json.get("visual_type") or analysis.required_visualization_type,
            "subtitle": sanitize_ai_output(str(llm_json.get("subtitle") or analysis.teaching_objective)),
            "props": llm_json.get("props") if isinstance(llm_json.get("props"), dict) else {},
            "scene_spec": llm_json.get("scene_spec"),
            "steps": llm_json.get("steps"),
            "check_question": sanitize_ai_output(str(llm_json.get("check_question") or "Can you explain this concept in your own words?")),
            "expected_concepts": llm_json.get("expected_concepts") or ["concept"],
        }
        return llm_only, provider_used

    # Predefined NCERT topics (only when exact topic requested) or dynamic local reasoning fallback
    if predefined_topic is not None and analysis.is_predefined_topic:
        lang: LanguageCode = analysis.language
        base_summary = (
            predefined_topic.simple_explanation[lang]
            if strategy == "simplified"
            else (
                predefined_topic.example_explanation[lang]
                if strategy == "example"
                else predefined_topic.summary[lang]
            )
        )
        base_data: Dict[str, Any] = {
            "topic_slug": predefined_topic.slug,
            "topic_title": predefined_topic.title,
            "predefined_topic": predefined_topic,
            "summary_text": base_summary,
            "check_question": predefined_topic.check_question[lang],
            "expected_concepts": list(predefined_topic.expected_concepts),
            "use_alternate": strategy == "alternate_visual",
        }
    else:
        base_data = synthesize_dynamic_lesson(
            question=question,
            analysis=analysis,
            simplify=simplify,
        )

    if isinstance(llm_json, dict) and llm_json.get("steps"):
        merged = dict(base_data)
        for key in (
            "topic_title",
            "summary_text",
            "component",
            "renderer",
            "visual_type",
            "subtitle",
            "props",
            "scene_spec",
            "steps",
            "check_question",
            "expected_concepts",
        ):
            if llm_json.get(key) is not None:
                merged[key] = llm_json[key]
        merged["summary_text"] = sanitize_ai_output(str(merged.get("summary_text", "")))
        merged["check_question"] = sanitize_ai_output(str(merged.get("check_question", "")))
        return merged, provider_used

    return base_data, provider_used
