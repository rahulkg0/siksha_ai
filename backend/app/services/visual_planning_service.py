from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.curriculum.ncert_catalog import CurriculumTopic
from app.schemas.teaching import (
    SceneAction,
    SceneActor,
    SceneFlow,
    SceneSpec,
    VisualComponentId,
    VisualPlan,
    VisualStep,
    VisualType,
)
from app.schemas.voice import LanguageCode
from app.services.animation_renderer_service import (
    ALLOWED_COMPONENTS,
    select_animation_component,
    validate_render_safety,
)
from app.services.safety_service import sanitize_ai_output


def _sanitize_scene_spec(raw: Optional[Dict[str, Any]]) -> Optional[SceneSpec]:
    if not isinstance(raw, dict):
        return None
    backdrop = str(raw.get("backdrop") or "neutral")
    if backdrop not in ("sky", "space", "lab", "bio", "physics", "earth", "neutral"):
        backdrop = "neutral"

    actors: List[SceneActor] = []
    valid_kinds = {
        "circle", "box", "sun", "earth", "moon", "prism", "heart_chamber", "organ",
        "station", "bulb", "battery", "lever_beam", "fulcrum", "weight", "wave",
        "raindrop", "molecule", "badge",
    }
    for idx, item in enumerate((raw.get("actors") or [])[:10]):
        if not isinstance(item, dict):
            continue
        kind = str(item.get("kind") or "box")
        if kind not in valid_kinds:
            kind = "box"
        actors.append(
            SceneActor(
                id=str(item.get("id") or f"actor-{idx}")[:64],
                label=sanitize_ai_output(str(item.get("label") or "Concept")[:100]),
                sublabel=sanitize_ai_output(str(item["sublabel"])[:100]) if item.get("sublabel") else None,
                kind=kind,  # type: ignore[arg-type]
                x=max(8.0, min(92.0, float(item.get("x", 50.0)))),
                y=max(14.0, min(86.0, float(item.get("y", 50.0)))),
                color=str(item.get("color") or "#2563EB")[:32],
                unit=str(item["unit"])[:32] if item.get("unit") else None,
            )
        )

    flows: List[SceneFlow] = []
    valid_styles = {"arrow", "dashed", "particles", "spectrum", "current", "force"}
    for idx, item in enumerate((raw.get("flows") or [])[:10]):
        if not isinstance(item, dict):
            continue
        style = str(item.get("style") or "arrow")
        if style not in valid_styles:
            style = "arrow"
        flows.append(
            SceneFlow(
                id=str(item.get("id") or f"flow-{idx}")[:64],
                from_id=str(item.get("from_id") or "")[:64],
                to_id=str(item.get("to_id") or "")[:64],
                label=sanitize_ai_output(str(item["label"])[:80]) if item.get("label") else None,
                color=str(item.get("color") or "#783CEB")[:32],
                style=style,  # type: ignore[arg-type]
            )
        )

    banner = raw.get("formula_banner")
    mode_data = raw.get("mode_data") if isinstance(raw.get("mode_data"), dict) else {}
    return SceneSpec(
        backdrop=backdrop,  # type: ignore[arg-type]
        actors=actors,
        flows=flows,
        formula_banner=sanitize_ai_output(str(banner)[:160]) if banner else None,
        mode_data=mode_data,
    )


def _sanitize_actions(raw_actions: Any, highlight_ids: List[str]) -> List[SceneAction]:
    valid_types = {"show", "animate", "highlight", "pulse", "flow", "orbit", "transform", "dim"}
    actions: List[SceneAction] = []
    if isinstance(raw_actions, list):
        for item in raw_actions[:8]:
            if not isinstance(item, dict) or not item.get("target"):
                continue
            atype = str(item.get("type") or "highlight")
            if atype not in valid_types:
                atype = "highlight"
            actions.append(
                SceneAction(
                    type=atype,  # type: ignore[arg-type]
                    target=str(item["target"])[:80],
                    action=str(item["action"])[:80] if item.get("action") else None,
                )
            )
    if not actions and highlight_ids:
        for hid in highlight_ids[:4]:
            actions.append(SceneAction(type="highlight", target=hid, action="pulse"))
    return actions


def build_dynamic_visual_plan(lesson_data: Dict[str, Any]) -> VisualPlan:
    """Validate and construct a safe VisualPlan from synthesized or LLM-generated lesson data."""
    component_id = str(lesson_data.get("component") or "labelled_illustration")
    if component_id not in ALLOWED_COMPONENTS:
        component_id = "labelled_illustration"
    meta = ALLOWED_COMPONENTS[component_id]

    raw_renderer = str(lesson_data.get("renderer") or meta["renderer"])
    renderer = raw_renderer if raw_renderer in ("svg", "lottie_svg", "threejs", "d3_svg", "canvas_svg") else str(meta["renderer"])
    raw_vis_type = str(lesson_data.get("visual_type") or meta["visual_type"])
    vis_type: VisualType = raw_vis_type if raw_vis_type in (
        "animated_diagram", "step_by_step_illustration", "2d_simulation", "3d_scene",
        "math_visualization", "interactive_graph", "timeline_map",
        "comparative_demonstration", "labelled_illustration",
    ) else meta["visual_type"]

    props = dict(meta.get("default_props", {}))
    if isinstance(lesson_data.get("props"), dict):
        props.update(lesson_data["props"])

    scene_spec = _sanitize_scene_spec(lesson_data.get("scene_spec"))

    steps: List[VisualStep] = []
    raw_steps = lesson_data.get("steps") or []
    for idx, raw in enumerate(raw_steps[:7], start=1):
        if not isinstance(raw, dict):
            continue
        highlights = [str(h)[:40] for h in (raw.get("highlight_ids") or [])[:6]]
        actions = _sanitize_actions(raw.get("actions"), highlights)
        steps.append(
            VisualStep(
                cue_id=str(raw.get("cue_id") or f"step-{idx}")[:40],
                step_number=idx,
                title=sanitize_ai_output(str(raw.get("title") or f"Step {idx}")[:120]),
                narration_segment=sanitize_ai_output(str(raw.get("narration_segment") or "Let's observe this step carefully.")[:1100]),
                display_text=sanitize_ai_output(str(raw.get("display_text") or "")[:750]) or str(raw.get("narration_segment") or "")[:300],
                highlight_ids=highlights,
                actions=actions,
                formula_or_key_term=sanitize_ai_output(str(raw["formula_or_key_term"])[:80]) if raw.get("formula_or_key_term") else None,
                duration_hint_ms=max(2000, min(15000, int(raw.get("duration_hint_ms") or 4300))),
            )
        )

    if not steps:
        steps = [
            VisualStep(
                cue_id="step-1",
                step_number=1,
                title="Concept Overview",
                narration_segment=str(lesson_data.get("summary_text") or "Let's explore this concept step by step."),
                display_text=str(lesson_data.get("summary_text") or "Concept visualization"),
                highlight_ids=[],
                actions=[],
                duration_hint_ms=4200,
            )
        ]

    plan = VisualPlan(
        component=component_id,  # type: ignore[arg-type]
        renderer=renderer,  # type: ignore[arg-type]
        visual_type=vis_type,
        title=sanitize_ai_output(str(lesson_data.get("topic_title") or "Interactive Lesson")[:180]),
        subtitle=sanitize_ai_output(str(lesson_data.get("subtitle") or "Synchronized AI visual explanation")[:200]),
        props=props,
        scene_spec=scene_spec,
        steps=steps,
        fallback_used=bool(lesson_data.get("fallback_used", False)),
    )
    return validate_render_safety(plan)


def build_visual_plan(
    topic: CurriculumTopic,
    language: LanguageCode,
    use_alternate: bool = False,
    llm_steps: Optional[List[Dict[str, Any]]] = None,
) -> VisualPlan:
    """Backward-compatible builder for curated CurriculumTopic blueprints."""
    component_id, renderer, props = select_animation_component(topic, use_alternate=use_alternate)
    subtitle = topic.visual_subtitle.get(language) or topic.visual_subtitle["en"]

    steps: List[VisualStep] = []
    if llm_steps:
        for idx, raw in enumerate(llm_steps[:6], start=1):
            base_step = topic.steps[min(idx - 1, len(topic.steps) - 1)]
            highlights = raw.get("highlight_ids")
            if not isinstance(highlights, list) or not highlights:
                highlights = base_step.highlight_ids
            hl_list = [str(h)[:40] for h in highlights[:5]]
            steps.append(
                VisualStep(
                    cue_id=str(raw.get("cue_id") or f"step-{idx}")[:40],
                    step_number=idx,
                    title=str(raw.get("title") or base_step.title.get(language, base_step.title["en"]))[:120],
                    narration_segment=str(raw.get("narration_segment") or base_step.narration.get(language, base_step.narration["en"]))[:1100],
                    display_text=str(raw.get("display_text") or base_step.display.get(language, base_step.display["en"]))[:750],
                    highlight_ids=hl_list,
                    actions=_sanitize_actions(raw.get("actions"), hl_list),
                    formula_or_key_term=str(raw.get("formula_or_key_term") or base_step.formula_or_key_term)[:80],
                    duration_hint_ms=max(2000, min(15000, int(raw.get("duration_hint_ms") or base_step.duration_hint_ms))),
                )
            )
    else:
        for idx, tmpl in enumerate(topic.steps, start=1):
            hl_list = list(tmpl.highlight_ids)
            steps.append(
                VisualStep(
                    cue_id=tmpl.cue_id,
                    step_number=idx,
                    title=tmpl.title.get(language) or tmpl.title["en"],
                    narration_segment=tmpl.narration.get(language) or tmpl.narration["en"],
                    display_text=tmpl.display.get(language) or tmpl.display["en"],
                    highlight_ids=hl_list,
                    actions=_sanitize_actions(None, hl_list),
                    formula_or_key_term=tmpl.formula_or_key_term,
                    duration_hint_ms=tmpl.duration_hint_ms,
                )
            )

    safe_component: VisualComponentId = (
        component_id if component_id in ALLOWED_COMPONENTS else "photosynthesis"  # type: ignore[assignment]
    )
    safe_renderer = renderer if renderer in ("svg", "lottie_svg", "threejs", "d3_svg", "canvas_svg") else "svg"

    return VisualPlan(
        component=safe_component,
        renderer=safe_renderer,  # type: ignore[arg-type]
        visual_type=ALLOWED_COMPONENTS.get(safe_component, {}).get("visual_type", "animated_diagram"),
        title=topic.title,
        subtitle=subtitle,
        props=props,
        steps=steps,
    )
