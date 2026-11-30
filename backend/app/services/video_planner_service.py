from __future__ import annotations

import hashlib
import logging
import re
from typing import Any, Dict, List, Optional

from app.core.config import Settings
from app.providers.llm_provider import generate_structured_json
from app.schemas.video import (
    AnimationActionType,
    CameraSpec,
    EnvironmentType,
    ParticleKind,
    ParticleStreamSpec,
    PrimitiveType,
    SceneActionSpec,
    SceneObjectSpec,
    VideoGenerateRequest,
    VideoLabelSpec,
    VideoPlanSpec,
    VideoSceneSpec,
)
from app.schemas.voice import LanguageCode
from app.services.safety_service import sanitize_ai_output

logger = logging.getLogger(__name__)

VALID_ENVIRONMENTS = {
    "space", "sky", "launchpad", "atmosphere", "forest_sunlight",
    "leaf_cellular", "ocean_lake", "lab", "bio_body", "circuit_board",
    "math_grid", "studio_dark",
}

VALID_PRIMITIVES = {
    "rocket", "exhaust_flame", "launchpad", "planet_earth", "sun", "moon",
    "falling_object", "force_arrow", "gravity_field", "lever_beam", "fulcrum_triangle",
    "weight_block", "light_ray", "prism_glass", "rainbow_arc", "water_droplet",
    "wave_sine", "human_heart", "lungs", "body_organs", "plant_whole",
    "leaf_cross_section", "chloroplast", "stomata_pore", "root_system",
    "atom", "molecule_co2", "molecule_o2", "molecule_h2o", "molecule_glucose",
    "combustion_spark", "water_body", "cloud", "rain_drops", "mountain_river",
    "power_plant", "transformer", "power_pylon", "house", "battery",
    "light_bulb", "wire_path", "fraction_bar", "fraction_pie",
    "right_triangle", "square_area",
}

VALID_ACTIONS = {
    "move", "rise", "fall", "rotate", "scale", "expand", "contract",
    "flow", "orbit", "collide", "split", "join", "appear", "disappear",
    "glow", "highlight", "follow_path",
}

VALID_PARTICLES = {
    "exhaust", "steam", "rain", "photons", "electrons",
    "molecules", "blood_o2", "blood_poor", "sparks",
}


def compute_video_cache_key(
    question: str,
    subject: str,
    class_level: int,
    language: LanguageCode,
    answer_digest: str = "",
) -> str:
    norm_q = re.sub(r"\s+", " ", question.strip().lower())
    raw = f"{norm_q}|{subject.strip().lower()}|{class_level}|{language}|{answer_digest}|sg_v3"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:20]


def _clamp(val: Any, lo: float, hi: float, default: float) -> float:
    try:
        return max(lo, min(hi, float(val)))
    except (TypeError, ValueError):
        return default


def _sanitize_scene(raw: Dict[str, Any], idx: int, safe_q: str) -> VideoSceneSpec:
    env_raw = str(raw.get("environment") or "studio_dark").strip()
    env: EnvironmentType = env_raw if env_raw in VALID_ENVIRONMENTS else "studio_dark"  # type: ignore[assignment]

    cam_raw = raw.get("camera") if isinstance(raw.get("camera"), dict) else {}
    camera = CameraSpec(
        start_x=_clamp(cam_raw.get("start_x"), -40.0, 40.0, 0.0),
        start_y=_clamp(cam_raw.get("start_y"), -40.0, 40.0, 0.0),
        start_zoom=_clamp(cam_raw.get("start_zoom"), 0.6, 2.5, 1.0),
        end_x=_clamp(cam_raw.get("end_x"), -40.0, 40.0, 0.0),
        end_y=_clamp(cam_raw.get("end_y"), -40.0, 40.0, 0.0),
        end_zoom=_clamp(cam_raw.get("end_zoom"), 0.6, 2.5, 1.05),
    )

    objects: List[SceneObjectSpec] = []
    seen_ids = set()
    for o_idx, o_raw in enumerate((raw.get("objects") or [])[:10], start=1):
        if not isinstance(o_raw, dict):
            continue
        prim_raw = str(o_raw.get("primitive") or "atom").strip()
        if prim_raw not in VALID_PRIMITIVES:
            continue
        oid = re.sub(r"[^a-zA-Z0-9_-]", "_", str(o_raw.get("id") or f"obj_{o_idx}"))[:48]
        if oid in seen_ids:
            oid = f"{oid}_{o_idx}"
        seen_ids.add(oid)
        lbl = o_raw.get("label")
        props = o_raw.get("props") if isinstance(o_raw.get("props"), dict) else {}
        objects.append(
            SceneObjectSpec(
                id=oid,
                primitive=prim_raw,  # type: ignore[arg-type]
                x=_clamp(o_raw.get("x"), 5.0, 95.0, 50.0),
                y=_clamp(o_raw.get("y"), 8.0, 92.0, 50.0),
                scale=_clamp(o_raw.get("scale"), 0.25, 2.8, 1.0),
                rotation=_clamp(o_raw.get("rotation"), -360.0, 360.0, 0.0),
                color=str(o_raw.get("color") or "#38BDF8")[:32],
                secondary_color=str(o_raw.get("secondary_color") or "#F43F5E")[:32],
                opacity=_clamp(o_raw.get("opacity"), 0.0, 1.0, 1.0),
                label=sanitize_ai_output(str(lbl)[:56]) if lbl else None,
                props=props,
            )
        )

    actions: List[SceneActionSpec] = []
    for a_raw in (raw.get("actions") or [])[:16]:
        if not isinstance(a_raw, dict):
            continue
        target_id = re.sub(r"[^a-zA-Z0-9_-]", "_", str(a_raw.get("target_id") or ""))[:48]
        if not target_id or target_id not in seen_ids:
            continue
        act_raw = str(a_raw.get("action") or "move").strip()
        act: AnimationActionType = act_raw if act_raw in VALID_ACTIONS else "move"  # type: ignore[assignment]
        to_scale = a_raw.get("to_scale")
        to_rot = a_raw.get("to_rotation")
        actions.append(
            SceneActionSpec(
                target_id=target_id,
                action=act,
                start_offset=_clamp(a_raw.get("start_offset"), 0.0, 14.0, 0.3),
                duration=_clamp(a_raw.get("duration"), 0.3, 14.0, 3.0),
                dx=_clamp(a_raw.get("dx"), -80.0, 80.0, 0.0),
                dy=_clamp(a_raw.get("dy"), -80.0, 80.0, 0.0),
                to_scale=_clamp(to_scale, 0.15, 3.0, 1.15) if to_scale is not None else None,
                to_rotation=_clamp(to_rot, -720.0, 720.0, 0.0) if to_rot is not None else None,
            )
        )

    particles: List[ParticleStreamSpec] = []
    for p_idx, p_raw in enumerate((raw.get("particles") or [])[:6], start=1):
        if not isinstance(p_raw, dict):
            continue
        kind_raw = str(p_raw.get("kind") or "molecules").strip()
        kind: ParticleKind = kind_raw if kind_raw in VALID_PARTICLES else "molecules"  # type: ignore[assignment]
        particles.append(
            ParticleStreamSpec(
                id=re.sub(r"[^a-zA-Z0-9_-]", "_", str(p_raw.get("id") or f"p_{p_idx}"))[:48],
                kind=kind,
                from_x=_clamp(p_raw.get("from_x"), 2.0, 98.0, 30.0),
                from_y=_clamp(p_raw.get("from_y"), 5.0, 95.0, 50.0),
                to_x=_clamp(p_raw.get("to_x"), 2.0, 98.0, 70.0),
                to_y=_clamp(p_raw.get("to_y"), 5.0, 95.0, 50.0),
                color=str(p_raw.get("color") or "#38BDF8")[:32],
                count=int(_clamp(p_raw.get("count"), 4, 20, 10)),
                label=sanitize_ai_output(str(p_raw["label"])[:40]) if p_raw.get("label") else None,
            )
        )

    dur = _clamp(raw.get("duration_seconds"), 5.5, 14.0, 8.0)
    narration = sanitize_ai_output(str(raw.get("narration") or raw.get("title") or safe_q)[:1000])

    # Ensure no scene is ever empty of animated objects
    if not objects:
        objects.append(
            SceneObjectSpec(id="core_obj", primitive="atom", x=50, y=48, scale=1.4, label=str(raw.get("title") or "")[:40])
        )
        actions.append(
            SceneActionSpec(target_id="core_obj", action="rotate", start_offset=0.2, duration=dur - 0.8, to_rotation=180)
        )

    return VideoSceneSpec(
        scene_id=f"sc-{idx:02d}",
        scene_number=idx,
        title=sanitize_ai_output(str(raw.get("title") or f"Scene {idx}")[:140]),
        subtitle=sanitize_ai_output(str(raw.get("subtitle") or "")[:200]),
        educational_objective=sanitize_ai_output(str(raw.get("educational_objective") or "")[:200]),
        environment=env,
        camera=camera,
        objects=objects,
        actions=actions,
        particles=particles,
        narration=narration,
        caption_text=sanitize_ai_output(str(raw.get("caption_text") or narration)[:220]),
        duration_seconds=dur,
        key_takeaway=sanitize_ai_output(str(raw.get("key_takeaway") or "")[:180]),
    )


def _build_compositional_fallback_scenes(req: VideoGenerateRequest) -> List[VideoSceneSpec]:
    """Domain-aware compositional Scene Graph fallback if LLM is offline/unavailable."""
    q = req.question.lower()
    if any(k in q for k in ("heart", "blood", "circulation")):
        raw_scenes = [
            {
                "title": "1. The Muscular Human Heart",
                "subtitle": "Four chambers beating ~72 times every minute",
                "environment": "bio_body",
                "camera": {"start_zoom": 0.9, "end_zoom": 1.15},
                "objects": [
                    {"id": "heart", "primitive": "human_heart", "x": 50, "y": 50, "scale": 1.1, "label": "Human Heart"},
                ],
                "actions": [
                    {"target_id": "heart", "action": "expand", "start_offset": 0.5, "duration": 1.2, "to_scale": 1.18},
                    {"target_id": "heart", "action": "contract", "start_offset": 1.8, "duration": 1.2, "to_scale": 1.04},
                ],
                "narration": "Your human heart is a muscular pump in your chest. It beats about seventy-two times every minute to keep blood moving through your body.",
                "duration_seconds": 8.0,
            },
            {
                "title": "2. Oxygen-Poor Blood Enters & Goes to Lungs",
                "subtitle": "Right Atrium → Right Ventricle → Pulmonary Artery → Lungs",
                "environment": "bio_body",
                "camera": {"start_x": -5, "start_zoom": 1.0, "end_y": -6, "end_zoom": 1.15},
                "objects": [
                    {"id": "heart", "primitive": "human_heart", "x": 45, "y": 60, "scale": 0.95},
                    {"id": "lungs", "primitive": "lungs", "x": 55, "y": 24, "scale": 0.95, "label": "Lungs (+O₂)"},
                ],
                "actions": [
                    {"target_id": "lungs", "action": "expand", "start_offset": 2.0, "duration": 2.5, "to_scale": 1.08},
                ],
                "particles": [
                    {"id": "p_poor", "kind": "blood_poor", "from_x": 38, "from_y": 56, "to_x": 52, "to_y": 28, "color": "#38BDF8", "count": 12, "label": "O₂-poor blood"},
                ],
                "narration": "Oxygen-poor blood enters the right atrium, moves to the right ventricle, and is pumped up to the lungs to pick up fresh oxygen.",
                "duration_seconds": 8.5,
            },
            {
                "title": "3. Oxygen-Rich Blood Circulates to the Body",
                "subtitle": "Lungs → Left Atrium → Left Ventricle → Aorta → Body Cells",
                "environment": "bio_body",
                "camera": {"start_y": -4, "start_zoom": 1.0, "end_y": 6, "end_zoom": 1.12},
                "objects": [
                    {"id": "lungs", "primitive": "lungs", "x": 42, "y": 22, "scale": 0.85},
                    {"id": "heart", "primitive": "human_heart", "x": 50, "y": 52, "scale": 0.95},
                    {"id": "body", "primitive": "body_organs", "x": 54, "y": 84, "scale": 1.0},
                ],
                "actions": [
                    {"target_id": "heart", "action": "highlight", "start_offset": 0.5, "duration": 3.0},
                ],
                "particles": [
                    {"id": "p_rich1", "kind": "blood_o2", "from_x": 46, "from_y": 26, "to_x": 56, "to_y": 48, "color": "#FB7185", "count": 10},
                    {"id": "p_rich2", "kind": "blood_o2", "from_x": 56, "from_y": 58, "to_x": 54, "to_y": 80, "color": "#FB7185", "count": 12, "label": "O₂-rich blood"},
                ],
                "narration": "Oxygen-rich blood returns to the left atrium, enters the strong left ventricle, and is pumped through the aorta to every cell in your body.",
                "duration_seconds": 8.5,
            },
        ]
    else:
        explanation = sanitize_ai_output(req.explanation or req.narration_script or req.question)
        raw_scenes = [
            {
                "title": req.question[:90],
                "subtitle": f"{req.subject} • Class {req.class_level}",
                "environment": "lab",
                "camera": {"start_zoom": 0.95, "end_zoom": 1.12},
                "objects": [
                    {"id": "obj1", "primitive": "atom", "x": 50, "y": 48, "scale": 1.4, "label": req.subject},
                ],
                "actions": [
                    {"target_id": "obj1", "action": "rotate", "start_offset": 0.2, "duration": 6.0, "to_rotation": 360},
                ],
                "narration": explanation[:400],
                "duration_seconds": 8.0,
            }
        ]
    return [_sanitize_scene(r, i, req.question) for i, r in enumerate(raw_scenes, start=1)]


async def plan_educational_video(
    req: VideoGenerateRequest,
    settings: Settings,
    video_id: str,
) -> VideoPlanSpec:
    """Generate a dynamic AI Visual Storyboard & Scene Graph for ANY unseen educational question."""
    answer_source = f"{req.explanation or ''}|{req.narration_script or ''}|{len(req.visual_scenes or [])}"
    answer_digest = hashlib.sha256(answer_source.encode("utf-8")).hexdigest()[:12]
    cache_key = compute_video_cache_key(
        req.question, req.subject, req.class_level, req.language, answer_digest=answer_digest
    )
    safe_q = sanitize_ai_output(req.question)

    steps_context = ""
    if req.visual_scenes:
        lines = []
        for idx, s in enumerate(req.visual_scenes[:8], start=1):
            t = sanitize_ai_output(str(s.get("title") or f"Step {idx}"))
            n = sanitize_ai_output(str(s.get("narration_segment") or s.get("caption") or ""))
            lines.append(f"Step {idx}: {t} — {n}")
        steps_context = "\n".join(lines)

    system_prompt = (
        "You are an Educational Animation Director building a genuine animated explainer video (like Kurzgesagt / TED-Ed) for Indian Class 6-8 students. "
        "NEVER output static label-box diagrams. Every scene must depict REAL PHYSICAL OBJECTS IN MOTION using our Scene Graph primitives.\n\n"
        "Allowed environments: space, sky, launchpad, atmosphere, forest_sunlight, leaf_cellular, ocean_lake, lab, bio_body, circuit_board, math_grid, studio_dark.\n"
        "Allowed primitives: rocket, exhaust_flame, launchpad, planet_earth, sun, moon, falling_object, force_arrow, gravity_field, "
        "lever_beam, fulcrum_triangle, weight_block, light_ray, prism_glass, rainbow_arc, water_droplet, wave_sine, "
        "human_heart, lungs, body_organs, plant_whole, leaf_cross_section, chloroplast, stomata_pore, root_system, "
        "atom, molecule_co2, molecule_o2, molecule_h2o, molecule_glucose, combustion_spark, water_body, cloud, rain_drops, mountain_river, "
        "power_plant, transformer, power_pylon, house, battery, light_bulb, wire_path, fraction_bar, fraction_pie, right_triangle, square_area.\n"
        "Allowed actions: move, rise, fall, rotate, scale, expand, contract, flow, orbit, collide, split, join, appear, disappear, glow, highlight.\n"
        "Allowed particle kinds: exhaust, steam, rain, photons, electrons, molecules, blood_o2, blood_poor, sparks.\n\n"
        "Return ONLY valid JSON with keys: title, scenes (array of 5 to 7 scenes, total ~45-58 seconds).\n"
        "Each scene MUST have:\n"
        "- title (str), subtitle (str), educational_objective (str), environment (str)\n"
        "- camera: {start_x (-20..20), start_y (-20..20), start_zoom (0.8..1.8), end_x, end_y, end_zoom}\n"
        "- objects: array of 2-6 objects: {id, primitive, x (10..90), y (15..85), scale (0.5..2.0), rotation, color, secondary_color, label (short optional string, omit if self-explanatory), props}\n"
        "- actions: array of 1-4 animations: {target_id, action, start_offset (0..5), duration (1..7), dx (-50..50), dy (-50..50), to_scale, to_rotation}\n"
        "- particles: array of 0-2 particle streams: {id, kind, from_x, from_y, to_x, to_y, color, count (6..16), label}\n"
        "- narration (20-32 words in requested language explaining what is visibly happening in that scene), caption_text, duration_seconds (6.5..9.5), key_takeaway.\n"
        "Do NOT write any HTML or JavaScript."
    )

    user_prompt = (
        f"Question: {safe_q}\n"
        f"Subject: {req.subject}\n"
        f"Class: {req.class_level}\n"
        f"Language: {req.language}\n"
        f"Teacher Explanation Summary: {(req.explanation or '')[:900]}\n"
        f"Teacher Narration: {(req.narration_script or '')[:1400]}\n"
        f"Teacher Steps:\n{steps_context[:1500]}"
    )

    llm_data, provider_used = await generate_structured_json(
        settings=settings,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=0.3,
    )

    if isinstance(llm_data, dict) and isinstance(llm_data.get("scenes"), list) and llm_data["scenes"]:
        try:
            scenes: List[VideoSceneSpec] = []
            cursor = 0.0
            for idx, raw in enumerate(llm_data["scenes"][:8], start=1):
                if not isinstance(raw, dict):
                    continue
                sc = _sanitize_scene(raw, idx, safe_q)
                sc.start_seconds = round(cursor, 2)
                cursor += sc.duration_seconds
                scenes.append(sc)
            if scenes:
                return VideoPlanSpec(
                    video_id=video_id,
                    cache_key=cache_key,
                    question=safe_q,
                    title=sanitize_ai_output(str(llm_data.get("title") or safe_q)[:180]),
                    subject=req.subject,
                    class_level=req.class_level,
                    language=req.language,
                    total_duration_seconds=round(cursor, 2),
                    planner_provider=provider_used,
                    scenes=scenes,
                )
        except Exception as exc:
            logger.warning("[VIDEO_PLANNER] Scene Graph parse failed, using compositional fallback: %s", exc)

    scenes = _build_compositional_fallback_scenes(req)
    cursor = 0.0
    for sc in scenes:
        sc.start_seconds = round(cursor, 2)
        cursor += sc.duration_seconds

    return VideoPlanSpec(
        video_id=video_id,
        cache_key=cache_key,
        question=safe_q,
        title=safe_q[:140],
        subject=req.subject,
        class_level=req.class_level,
        language=req.language,
        total_duration_seconds=round(cursor, 2),
        planner_provider="shiksha_compositional_fallback",
        scenes=scenes,
    )
