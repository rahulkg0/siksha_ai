from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

LanguageCode = Literal["en", "hi", "hinglish"]

FollowUpAction = Literal[
    "simple",
    "hindi",
    "example",
    "another_animation",
    "step_by_step",
    "dont_understand",
]

VisualType = Literal[
    "animated_diagram",
    "step_by_step_illustration",
    "2d_simulation",
    "3d_scene",
    "math_visualization",
    "interactive_graph",
    "timeline_map",
    "comparative_demonstration",
    "labelled_illustration",
]

VisualComponentId = Literal[
    "photosynthesis",
    "fraction_visualizer",
    "water_cycle",
    "electric_circuit",
    "grammar_sentence",
    "solar_system_3d",
    "dynamic_scene",
    "math_dynamic",
    "threejs_scene",
    "comparative_board",
    "timeline_map",
    "labelled_illustration",
]


class SceneAction(BaseModel):
    type: Literal["show", "animate", "highlight", "pulse", "flow", "orbit", "transform", "dim"] = "highlight"
    target: str = Field(..., min_length=1, max_length=80)
    action: Optional[str] = Field(default=None, max_length=80)


class SceneActor(BaseModel):
    id: str = Field(..., min_length=1, max_length=64)
    label: str = Field(..., min_length=1, max_length=100)
    sublabel: Optional[str] = Field(default=None, max_length=100)
    kind: Literal[
        "circle",
        "box",
        "sun",
        "earth",
        "moon",
        "prism",
        "heart_chamber",
        "organ",
        "station",
        "bulb",
        "battery",
        "lever_beam",
        "fulcrum",
        "weight",
        "wave",
        "raindrop",
        "molecule",
        "badge",
    ] = "box"
    x: float = Field(default=50.0, ge=0.0, le=100.0)
    y: float = Field(default=50.0, ge=0.0, le=100.0)
    color: str = Field(default="#2563EB", max_length=32)
    unit: Optional[str] = Field(default=None, max_length=32)


class SceneFlow(BaseModel):
    id: str = Field(..., min_length=1, max_length=64)
    from_id: str = Field(..., min_length=1, max_length=64)
    to_id: str = Field(..., min_length=1, max_length=64)
    label: Optional[str] = Field(default=None, max_length=80)
    color: str = Field(default="#783CEB", max_length=32)
    style: Literal["arrow", "dashed", "particles", "spectrum", "current", "force"] = "arrow"


class SceneSpec(BaseModel):
    backdrop: Literal["sky", "space", "lab", "bio", "physics", "earth", "neutral"] = "neutral"
    actors: List[SceneActor] = Field(default_factory=list)
    flows: List[SceneFlow] = Field(default_factory=list)
    formula_banner: Optional[str] = Field(default=None, max_length=160)
    mode_data: Dict[str, Any] = Field(default_factory=dict)


class VisualStep(BaseModel):
    cue_id: str = Field(..., min_length=1, max_length=40)
    step_number: int = Field(..., ge=1, le=10)
    title: str = Field(..., min_length=1, max_length=120)
    narration_segment: str = Field(..., min_length=1, max_length=1200)
    display_text: str = Field(..., min_length=1, max_length=800)
    highlight_ids: List[str] = Field(default_factory=list)
    actions: List[SceneAction] = Field(default_factory=list)
    formula_or_key_term: Optional[str] = None
    duration_hint_ms: int = Field(default=4200, ge=1200, le=25000)


class VisualPlan(BaseModel):
    component: VisualComponentId
    renderer: Literal["svg", "lottie_svg", "threejs", "d3_svg", "canvas_svg"]
    visual_type: VisualType = "animated_diagram"
    title: str
    subtitle: str
    props: Dict[str, Any] = Field(default_factory=dict)
    scene_spec: Optional[SceneSpec] = None
    steps: List[VisualStep] = Field(..., min_length=1, max_length=8)
    fallback_used: bool = False


class QuestionUnderstandingResult(BaseModel):
    subject: str
    topic: str
    subtopic: str
    class_level: int = Field(default=7, ge=6, le=8)
    difficulty_level: Literal["foundation", "core", "challenge"] = "core"
    language: LanguageCode = "hinglish"
    teaching_objective: str
    required_visualization_type: VisualType = "animated_diagram"
    is_confusion_signal: bool = False
    is_predefined_topic: bool = False


class AskRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=800)
    class_level: Optional[Literal[6, 7, 8]] = None
    subject: Optional[str] = Field(default=None, max_length=64)
    preferred_language: Optional[LanguageCode] = None
    session_id: Optional[str] = None


class FollowUpRequest(BaseModel):
    session_id: str
    action: FollowUpAction
    topic_slug: Optional[str] = None
    preferred_language: Optional[LanguageCode] = None


class TeachingResponse(BaseModel):
    session_id: str
    topic_slug: str
    topic_title: str
    subject: str
    class_level: int
    difficulty_level: Literal["foundation", "core", "challenge"]
    detected_language: LanguageCode
    summary_text: str
    narration_text: str
    visual_plan: VisualPlan
    check_question: str
    expected_concepts: List[str]
    provider: str
    question_analysis: Optional[QuestionUnderstandingResult] = None
    tutor_strategy: str = "dynamic_visual"


class EvaluateAnswerRequest(BaseModel):
    session_id: str
    question_asked: str = Field(..., min_length=2, max_length=500)
    student_answer: str = Field(..., min_length=1, max_length=800)
    topic_slug: str = Field(..., min_length=1, max_length=120)
    expected_concepts: List[str] = Field(default_factory=list)
    preferred_language: Optional[LanguageCode] = None


class EvaluateAnswerResponse(BaseModel):
    session_id: str
    is_correct: bool
    understanding_score: float = Field(..., ge=0.0, le=1.0)
    understood_concepts: List[str]
    missing_concepts: List[str]
    feedback_text: str
    encouragement: str
    next_hint: Optional[str] = None
    suggest_another_visual: bool = False
    alternate_visual_plan: Optional[VisualPlan] = None
