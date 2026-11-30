export type LanguageCode = "en" | "hi" | "hinglish";

export type FollowUpAction =
  | "simple"
  | "hindi"
  | "example"
  | "another_animation"
  | "step_by_step"
  | "dont_understand";

export type VisualType =
  | "animated_diagram"
  | "step_by_step_illustration"
  | "2d_simulation"
  | "3d_scene"
  | "math_visualization"
  | "interactive_graph"
  | "timeline_map"
  | "comparative_demonstration"
  | "labelled_illustration";

export type VisualComponentId =
  | "photosynthesis"
  | "fraction_visualizer"
  | "water_cycle"
  | "electric_circuit"
  | "grammar_sentence"
  | "solar_system_3d"
  | "dynamic_scene"
  | "math_dynamic"
  | "threejs_scene"
  | "comparative_board"
  | "timeline_map"
  | "labelled_illustration";

export interface StudentProfile {
  id: string;
  username: string;
  display_name: string;
  class_level: number;
  preferred_language: LanguageCode;
  subjects: string[];
  onboarding_completed: boolean;
  created_at: string;
}

export interface AuthResponse {
  student: StudentProfile;
  access_token: string;
  token_type: string;
}

export interface SceneAction {
  type: "show" | "animate" | "highlight" | "pulse" | "flow" | "orbit" | "transform" | "dim";
  target: string;
  action?: string | null;
}

export interface SceneActor {
  id: string;
  label: string;
  sublabel?: string | null;
  kind: string;
  x: number;
  y: number;
  color: string;
  unit?: string | null;
}

export interface SceneFlow {
  id: string;
  from_id: string;
  to_id: string;
  label?: string | null;
  color: string;
  style: "arrow" | "dashed" | "particles" | "spectrum" | "current" | "force";
}

export interface SceneSpec {
  backdrop: "sky" | "space" | "lab" | "bio" | "physics" | "earth" | "neutral";
  actors: SceneActor[];
  flows: SceneFlow[];
  formula_banner?: string | null;
  mode_data: Record<string, unknown>;
}

export interface VisualStep {
  cue_id: string;
  step_number: number;
  title: string;
  narration_segment: string;
  display_text: string;
  highlight_ids: string[];
  actions?: SceneAction[];
  formula_or_key_term?: string | null;
  duration_hint_ms: number;
}

export interface VisualPlan {
  component: VisualComponentId;
  renderer: "svg" | "lottie_svg" | "threejs" | "d3_svg" | "canvas_svg";
  visual_type?: VisualType;
  title: string;
  subtitle: string;
  props: Record<string, unknown>;
  scene_spec?: SceneSpec | null;
  steps: VisualStep[];
  fallback_used?: boolean;
}

export interface QuestionUnderstandingResult {
  subject: string;
  topic: string;
  subtopic: string;
  class_level: number;
  difficulty_level: "foundation" | "core" | "challenge";
  language: LanguageCode;
  teaching_objective: string;
  required_visualization_type: VisualType;
  is_confusion_signal?: boolean;
  is_predefined_topic?: boolean;
}

export interface TeachingResponse {
  session_id: string;
  topic_slug: string;
  topic_title: string;
  subject: string;
  class_level: number;
  difficulty_level: "foundation" | "core" | "challenge";
  detected_language: LanguageCode;
  summary_text: string;
  narration_text: string;
  visual_plan: VisualPlan;
  check_question: string;
  expected_concepts: string[];
  provider: string;
  question_analysis?: QuestionUnderstandingResult | null;
  tutor_strategy?: string;
}

export interface EvaluateAnswerResponse {
  session_id: string;
  is_correct: boolean;
  understanding_score: number;
  understood_concepts: string[];
  missing_concepts: string[];
  feedback_text: string;
  encouragement: string;
  next_hint?: string | null;
  suggest_another_visual: boolean;
  alternate_visual_plan?: VisualPlan | null;
}

export interface SpeechBeat {
  text: string;
  pause_after_ms: number;
}

export interface SynthesizeResponse {
  provider: string;
  language: LanguageCode;
  bcp47_tag: string;
  rate: number;
  audio_base64?: string | null;
  mime_type?: string | null;
  use_browser_tts: boolean;
  clean_text: string;
  natural_text?: string;
  cue_id?: string | null;
  voice_identity?: string;
  estimated_duration_ms?: number;
  beats?: SpeechBeat[];
  warning?: string | null;
}

export interface HealthStatusResponse {
  status: string;
  database: string;
  ai_provider_configured: boolean;
  demo_mode: boolean;
  llm_provider: string;
  tts_provider: string;
  neural_tts_configured: boolean;
  video_renderer_available: boolean;
}

export interface TranscriptionResponse {
  transcript: string;
  detected_language: LanguageCode;
  bcp47_tag: string;
  provider: string;
  browser_fallback_recommended: boolean;
  confidence?: number;
  is_reliable?: boolean;
  rejection_reason?: string | null;
  stt_language_code?: string | null;
}

export interface QuizQuestionPublic {
  id: string;
  prompt: string;
  options: string[];
  hint: string;
  concept_tag: string;
}

export interface QuizGenerateResponse {
  quiz_id: string;
  subject: string;
  topic_slug: string;
  topic_title: string;
  class_level: number;
  language: LanguageCode;
  questions: QuizQuestionPublic[];
}

export interface QuizQuestionReview {
  question_id: string;
  prompt: string;
  selected_index: number;
  correct_index: number;
  is_correct: boolean;
  explanation: string;
  concept_tag: string;
}

export interface QuizSubmitResponse {
  attempt_id: string;
  score: number;
  total_questions: number;
  percentage: number;
  feedback_summary: string;
  mastery_score: number;
  review: QuizQuestionReview[];
  created_at: string;
}

export interface TopicProgressOut {
  subject: string;
  topic_slug: string;
  topic_title: string;
  class_level: number;
  mastery_score: number;
  sessions_count: number;
  quizzes_count: number;
  last_quiz_percentage?: number | null;
  last_studied_at: string;
}

export interface RecentLessonOut {
  session_id: string;
  subject: string;
  topic_slug: string;
  topic_title: string;
  class_level: number;
  language: string;
  visual_component: string;
  understanding_score?: number | null;
  created_at: string;
}

export interface RecentQuizOut {
  attempt_id: string;
  subject: string;
  topic_slug: string;
  topic_title: string;
  score: number;
  total_questions: number;
  percentage: number;
  created_at: string;
}

export interface RecommendedLessonOut {
  subject: string;
  topic_slug: string;
  topic_title: string;
  class_level: number;
  visual_component: string;
  reason: string;
  sample_question: string;
}

export interface DashboardSummaryResponse {
  student_name: string;
  class_level: number;
  preferred_language: string;
  subjects: string[];
  total_lessons: number;
  total_quizzes: number;
  average_quiz_score: number;
  overall_mastery: number;
  recent_lessons: RecentLessonOut[];
  recent_quizzes: RecentQuizOut[];
  topic_progress: TopicProgressOut[];
  strong_topics: TopicProgressOut[];
  weak_topics: TopicProgressOut[];
  recommended_lessons: RecommendedLessonOut[];
}

export interface CurriculumTopicItem {
  topic_slug: string;
  topic_title: string;
  subject: string;
  class_level: number;
  visual_component: string;
  sample_questions: string[];
}

export type VideoJobStatus =
  | "queued"
  | "planning"
  | "synthesizing_audio"
  | "rendering_video"
  | "completed"
  | "failed";

export interface VideoSceneSpec {
  scene_number: number;
  title: string;
  subtitle: string;
  narration: string;
  caption_text: string;
  duration_seconds: number;
  start_seconds: number;
  visual_type: string;
  key_takeaway: string;
}

export interface VideoJobResponse {
  job_id: string;
  cache_key: string;
  status: VideoJobStatus;
  progress_pct: number;
  current_stage: string;
  title: string;
  subject: string;
  class_level: number;
  language: LanguageCode;
  duration_seconds: number;
  video_url?: string | null;
  thumbnail_url?: string | null;
  captions_url?: string | null;
  scenes: VideoSceneSpec[];
  cached: boolean;
  error_message?: string | null;
  render_time_seconds?: number | null;
}
