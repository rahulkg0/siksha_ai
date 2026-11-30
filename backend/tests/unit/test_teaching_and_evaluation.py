from __future__ import annotations

from app.curriculum.ncert_catalog import TOPIC_BY_SLUG, find_matching_topic
from app.services.animation_service import ALLOWED_COMPONENTS, select_animation_component
from app.services.visual_service import build_visual_plan


def test_topic_matching_and_visual_plan_sync():
    topic = find_matching_topic("Explain photosynthesis in Hindi", class_level=7)
    assert topic.slug == "photosynthesis"

    plan = build_visual_plan(topic, language="hi")
    assert plan.component == "photosynthesis"
    assert len(plan.steps) == 5
    assert [s.cue_id for s in plan.steps] == ["step-1", "step-2", "step-3", "step-4", "step-5"]


def test_animation_selection_whitelist_and_bounds():
    frac_topic = TOPIC_BY_SLUG["fractions-and-ratios"]
    comp_id, renderer, props = select_animation_component(frac_topic, use_alternate=False)
    assert comp_id in ALLOWED_COMPONENTS
    assert comp_id == "fraction_visualizer"
    assert renderer == "svg"
    assert 1 <= props["numerator"] <= props["denominator"] <= 12

    alt_id, _, _ = select_animation_component(frac_topic, use_alternate=True)
    assert alt_id in ALLOWED_COMPONENTS
    assert alt_id != comp_id
