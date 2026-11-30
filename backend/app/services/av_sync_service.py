from __future__ import annotations

from typing import Any, Dict, List

from app.core.config import Settings
from app.providers.tts_provider import synthesize_audio
from app.schemas.teaching import VisualPlan
from app.schemas.voice import LanguageCode, SynthesizeRequest


async def build_sync_cue_packet(
    step_idx: int,
    plan: VisualPlan,
    language: LanguageCode,
    settings: Settings,
    include_audio: bool = False,
) -> Dict[str, Any]:
    """Build synchronized narration cue + animation action + completion timing metadata."""
    step = plan.steps[step_idx]
    packet: Dict[str, Any] = {
        "type": "narration_cue",
        "scene_id": f"{plan.component}:{step.cue_id}",
        "cue_id": step.cue_id,
        "step_number": step.step_number,
        "title": step.title,
        "narration_segment": step.narration_segment,
        "display_text": step.display_text,
        "highlight_ids": step.highlight_ids,
        "actions": [a.model_dump() for a in step.actions],
        "formula_or_key_term": step.formula_or_key_term,
        "duration_hint_ms": step.duration_hint_ms,
    }

    if include_audio:
        tts = await synthesize_audio(
            SynthesizeRequest(text=step.narration_segment, language=language, cue_id=step.cue_id),
            settings,
        )
        packet["audio"] = tts.model_dump()
    return packet


def list_step_timelines(plan: VisualPlan) -> List[Dict[str, Any]]:
    timeline: List[Dict[str, Any]] = []
    offset = 0
    for s in plan.steps:
        timeline.append(
            {
                "scene_id": f"{plan.component}:{s.cue_id}",
                "cue_id": s.cue_id,
                "start_ms": offset,
                "end_ms": offset + s.duration_hint_ms,
                "actions": [a.model_dump() for a in s.actions],
            }
        )
        offset += s.duration_hint_ms
    return timeline
