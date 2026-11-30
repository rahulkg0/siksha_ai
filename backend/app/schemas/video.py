from __future__ import annotations

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field

from app.schemas.voice import LanguageCode

VideoJobStatus = Literal[
    "queued",
    "planning",
    "synthesizing_audio",
    "rendering_video",
    "completed",
    "failed",
]

EnvironmentType = Literal[
    "space",
    "sky",
    "launchpad",
    "atmosphere",
    "forest_sunlight",
    "leaf_cellular",
    "ocean_lake",
    "lab",
    "bio_body",
    "circuit_board",
    "math_grid",
    "studio_dark",
]

PrimitiveType = Literal[
    "rocket",
    "exhaust_flame",
    "launchpad",
    "planet_earth",
    "sun",
    "moon",
    "falling_object",
    "force_arrow",
    "gravity_field",
    "lever_beam",
    "fulcrum_triangle",
    "weight_block",
    "light_ray",
    "prism_glass",
    "rainbow_arc",
    "water_droplet",
    "wave_sine",
    "human_heart",
    "lungs",
    "body_organs",
    "plant_whole",
    "leaf_cross_section",
    "chloroplast",
    "stomata_pore",
    "root_system",
    "atom",
    "molecule_co2",
    "molecule_o2",
    "molecule_h2o",
    "molecule_glucose",
    "combustion_spark",
    "water_body",
    "cloud",
    "rain_drops",
    "mountain_river",
    "power_plant",
    "transformer",
    "power_pylon",
    "house",
    "battery",
    "light_bulb",
    "wire_path",
    "fraction_bar",
    "fraction_pie",
    "right_triangle",
    "square_area",
]

AnimationActionType = Literal[
    "move",
    "rise",
    "fall",
    "rotate",
    "scale",
    "expand",
    "contract",
    "flow",
    "orbit",
    "collide",
    "split",
    "join",
    "appear",
    "disappear",
    "glow",
    "highlight",
    "follow_path",
]

ParticleKind = Literal[
    "exhaust",
    "steam",
    "rain",
    "photons",
    "electrons",
    "molecules",
    "blood_o2",
    "blood_poor",
    "sparks",
]


class CameraSpec(BaseModel):
    start_x: float = Field(default=0.0, ge=-45.0, le=45.0)
    start_y: float = Field(default=0.0, ge=-45.0, le=45.0)
    start_zoom: float = Field(default=1.0, ge=0.5, le=2.8)
    end_x: float = Field(default=0.0, ge=-45.0, le=45.0)
    end_y: float = Field(default=0.0, ge=-45.0, le=45.0)
    end_zoom: float = Field(default=1.0, ge=0.5, le=2.8)


class SceneObjectSpec(BaseModel):
    id: str = Field(..., min_length=1, max_length=64)
    primitive: PrimitiveType
    x: float = Field(default=50.0, ge=2.0, le=98.0)
    y: float = Field(default=50.0, ge=5.0, le=95.0)
    scale: float = Field(default=1.0, ge=0.2, le=3.0)
    rotation: float = Field(default=0.0, ge=-360.0, le=360.0)
    color: str = Field(default="#38BDF8", max_length=32)
    secondary_color: str = Field(default="#F43F5E", max_length=32)
    opacity: float = Field(default=1.0, ge=0.0, le=1.0)
    label: Optional[str] = Field(default=None, max_length=64)
    # Optional primitive-specific metadata (e.g. numerator/denominator, angle, highlight parts)
    props: Dict[str, object] = Field(default_factory=dict)


class SceneActionSpec(BaseModel):
    target_id: str = Field(..., min_length=1, max_length=64)
    action: AnimationActionType
    start_offset: float = Field(default=0.2, ge=0.0, le=20.0)
    duration: float = Field(default=2.0, ge=0.2, le=20.0)
    dx: float = Field(default=0.0, ge=-100.0, le=100.0)
    dy: float = Field(default=0.0, ge=-100.0, le=100.0)
    to_scale: Optional[float] = Field(default=None, ge=0.1, le=3.5)
    to_rotation: Optional[float] = Field(default=None, ge=-720.0, le=720.0)
    path_points: List[List[float]] = Field(default_factory=list)


class ParticleStreamSpec(BaseModel):
    id: str = Field(..., min_length=1, max_length=64)
    kind: ParticleKind = "molecules"
    from_x: float = Field(default=30.0, ge=0.0, le=100.0)
    from_y: float = Field(default=50.0, ge=0.0, le=100.0)
    to_x: float = Field(default=70.0, ge=0.0, le=100.0)
    to_y: float = Field(default=50.0, ge=0.0, le=100.0)
    color: str = Field(default="#38BDF8", max_length=32)
    count: int = Field(default=10, ge=2, le=24)
    label: Optional[str] = Field(default=None, max_length=48)


class VideoLabelSpec(BaseModel):
    id: str = Field(..., max_length=64)
    text: str = Field(..., max_length=120)
    x: float = Field(default=50.0, ge=0.0, le=100.0)
    y: float = Field(default=50.0, ge=0.0, le=100.0)
    color: str = Field(default="#E2E8F0", max_length=32)


class VideoSceneSpec(BaseModel):
    scene_id: str = Field(default="sc-01", max_length=32)
    scene_number: int = Field(..., ge=1, le=12)
    title: str = Field(..., min_length=1, max_length=160)
    subtitle: str = Field(default="", max_length=240)
    educational_objective: str = Field(default="", max_length=240)
    environment: EnvironmentType = "studio_dark"
    camera: CameraSpec = Field(default_factory=CameraSpec)
    objects: List[SceneObjectSpec] = Field(default_factory=list)
    actions: List[SceneActionSpec] = Field(default_factory=list)
    particles: List[ParticleStreamSpec] = Field(default_factory=list)
    narration: str = Field(..., min_length=1, max_length=1200)
    caption_text: str = Field(default="", max_length=1200)
    duration_seconds: float = Field(default=8.0, ge=3.0, le=25.0)
    start_seconds: float = Field(default=0.0, ge=0.0)
    highlight_ids: List[str] = Field(default_factory=list)
    labels: List[VideoLabelSpec] = Field(default_factory=list)
    key_takeaway: str = Field(default="", max_length=240)
    audio_filename: Optional[str] = None


class VideoPlanSpec(BaseModel):
    video_id: str = Field(..., max_length=64)
    cache_key: str = Field(..., max_length=64)
    question: str = Field(..., min_length=1, max_length=500)
    title: str = Field(..., min_length=1, max_length=200)
    subject: str = Field(default="Science", max_length=80)
    class_level: int = Field(default=7, ge=6, le=8)
    language: LanguageCode = "en"
    total_duration_seconds: float = Field(default=48.0, ge=10.0, le=180.0)
    planner_provider: str = "shiksha_storyboard_engine"
    scenes: List[VideoSceneSpec] = Field(..., min_length=1, max_length=12)


class VideoGenerateRequest(BaseModel):
    question: str = Field(..., min_length=2, max_length=500)
    subject: str = Field(default="Science", max_length=80)
    class_level: Literal[6, 7, 8] = 7
    explanation: Optional[str] = Field(default=None, max_length=4000)
    language: LanguageCode = "en"
    narration_script: Optional[str] = Field(default=None, max_length=5000)
    visual_scenes: Optional[List[Dict[str, object]]] = None
    force_regenerate: bool = False


class VideoJobResponse(BaseModel):
    job_id: str
    cache_key: str
    status: VideoJobStatus
    progress_pct: int = Field(default=0, ge=0, le=100)
    current_stage: str = "Queued"
    title: str = ""
    subject: str = "Science"
    class_level: int = 7
    language: LanguageCode = "en"
    duration_seconds: float = 0.0
    video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    captions_url: Optional[str] = None
    scenes: List[VideoSceneSpec] = Field(default_factory=list)
    cached: bool = False
    error_message: Optional[str] = None
    render_time_seconds: Optional[float] = None
