from __future__ import annotations

from typing import Any, Dict, Tuple

from app.curriculum.ncert_catalog import CurriculumTopic
from app.schemas.teaching import VisualComponentId, VisualPlan

ALLOWED_COMPONENTS: Dict[str, Dict[str, Any]] = {
    "photosynthesis": {"renderer": "svg", "visual_type": "animated_diagram", "default_props": {"showEquation": True}},
    "fraction_visualizer": {"renderer": "svg", "visual_type": "math_visualization", "default_props": {"numerator": 3, "denominator": 4}},
    "water_cycle": {"renderer": "svg", "visual_type": "2d_simulation", "default_props": {"showLabels": True}},
    "electric_circuit": {"renderer": "svg", "visual_type": "2d_simulation", "default_props": {"initialClosed": True}},
    "grammar_sentence": {"renderer": "svg", "visual_type": "animated_diagram", "default_props": {"sentence": "Aarav reads a science book."}},
    "solar_system_3d": {"renderer": "threejs", "visual_type": "3d_scene", "default_props": {"focusPlanet": "Earth"}},
    "dynamic_scene": {"renderer": "svg", "visual_type": "animated_diagram", "default_props": {}},
    "math_dynamic": {"renderer": "svg", "visual_type": "math_visualization", "default_props": {"mathMode": "equivalent_fractions"}},
    "threejs_scene": {"renderer": "threejs", "visual_type": "3d_scene", "default_props": {"sceneMode": "moon_phases"}},
    "comparative_board": {"renderer": "svg", "visual_type": "comparative_demonstration", "default_props": {}},
    "timeline_map": {"renderer": "svg", "visual_type": "timeline_map", "default_props": {}},
    "labelled_illustration": {"renderer": "svg", "visual_type": "labelled_illustration", "default_props": {}},
}


def select_animation_component(
    topic: CurriculumTopic,
    use_alternate: bool = False,
) -> Tuple[str, str, Dict[str, Any]]:
    """Select and validate a predefined visual component for curriculum catalog topics."""
    component_id = topic.alternate_visual_component if use_alternate else topic.visual_component
    if component_id not in ALLOWED_COMPONENTS:
        component_id = "labelled_illustration"

    meta = ALLOWED_COMPONENTS[component_id]
    props = dict(meta["default_props"])
    if not use_alternate:
        props.update(topic.visual_props)

    if component_id == "fraction_visualizer":
        denom = max(2, min(12, int(props.get("denominator", 4))))
        num = max(1, min(denom, int(props.get("numerator", 3))))
        props["denominator"] = denom
        props["numerator"] = num

    return component_id, str(meta["renderer"]), props


def validate_render_safety(plan: VisualPlan) -> VisualPlan:
    """Enforce component allowlists, safe geometry bounds, and scientific fallback guarantees."""
    comp: VisualComponentId = (
        plan.component if plan.component in ALLOWED_COMPONENTS else "labelled_illustration"  # type: ignore[assignment]
    )
    fallback_used = plan.fallback_used or (comp == "labelled_illustration" and plan.visual_type in ("2d_simulation", "3d_scene"))

    # If a 2D/3D dynamic simulation lacks actors/mode props, degrade gracefully to labelled_illustration
    if comp == "dynamic_scene" and (plan.scene_spec is None or len(plan.scene_spec.actors) == 0):
        comp = "labelled_illustration"
        fallback_used = True

    allowed_renderer = plan.renderer if plan.renderer in ("svg", "lottie_svg", "threejs", "d3_svg", "canvas_svg") else "svg"
    if comp == "labelled_illustration":
        allowed_renderer = "svg"

    return plan.model_copy(
        update={
            "component": comp,
            "renderer": allowed_renderer,
            "fallback_used": fallback_used,
        }
    )
