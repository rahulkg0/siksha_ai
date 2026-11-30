import type {
  AuthResponse,
  CurriculumTopicItem,
  DashboardSummaryResponse,
  EvaluateAnswerResponse,
  FollowUpAction,
  HealthStatusResponse,
  LanguageCode,
  QuizGenerateResponse,
  QuizSubmitResponse,
  StudentProfile,
  SynthesizeResponse,
  TeachingResponse,
  TranscriptionResponse,
  VideoJobResponse,
} from "./types";

const TOKEN_STORAGE_KEY = "shiksha_access_token";

export function getApiBaseUrl(): string {
  if (typeof window === "undefined") {
    return process.env.INTERNAL_API_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
  }
  return process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
}

export function getWsBaseUrl(): string {
  const api = getApiBaseUrl();
  if (api.startsWith("https://")) {
    return api.replace("https://", "wss://");
  }
  return api.replace("http://", "ws://");
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  try {
    return window.sessionStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  try {
    if (token) {
      window.sessionStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      window.sessionStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // Ignore storage unavailability
  }
}

async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const base = getApiBaseUrl();
  const token = getStoredToken();
  const headers = new Headers(init.headers);
  if (!(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${base}${path}`, {
    ...init,
    headers,
    credentials: "include",
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const errBody = await res.json();
      if (errBody?.error?.message) {
        message = errBody.error.message;
      } else if (errBody?.detail) {
        message = String(errBody.detail);
      }
    } catch {
      // keep default message
    }
    throw new Error(message);
  }

  return (await res.json()) as T;
}

export async function loginDemoStudent(): Promise<AuthResponse> {
  const data = await apiFetch<AuthResponse>("/api/v1/auth/demo", { method: "POST" });
  setStoredToken(data.access_token);
  return data;
}

export async function registerStudent(payload: {
  username: string;
  display_name: string;
  password: string;
  class_level: 6 | 7 | 8;
  preferred_language: LanguageCode;
  subjects: string[];
}): Promise<AuthResponse> {
  const data = await apiFetch<AuthResponse>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  setStoredToken(data.access_token);
  return data;
}

export async function loginStudent(username: string, password: string): Promise<AuthResponse> {
  const data = await apiFetch<AuthResponse>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
  setStoredToken(data.access_token);
  return data;
}

export async function fetchCurrentStudent(): Promise<StudentProfile | null> {
  try {
    return await apiFetch<StudentProfile>("/api/v1/auth/me");
  } catch {
    return null;
  }
}

export async function ensureDemoSession(): Promise<StudentProfile> {
  const existing = await fetchCurrentStudent();
  if (existing) return existing;
  const demo = await loginDemoStudent();
  return demo.student;
}

export async function updateOnboarding(payload: {
  display_name?: string;
  class_level: 6 | 7 | 8;
  preferred_language: LanguageCode;
  subjects: string[];
}): Promise<StudentProfile> {
  return apiFetch<StudentProfile>("/api/v1/auth/onboarding", {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export async function logoutStudent(): Promise<void> {
  try {
    await apiFetch<{ status: string }>("/api/v1/auth/logout", { method: "POST" });
  } finally {
    setStoredToken(null);
  }
}

export async function askTeacher(payload: {
  question: string;
  class_level?: 6 | 7 | 8;
  subject?: string;
  preferred_language?: LanguageCode;
  session_id?: string;
}): Promise<TeachingResponse> {
  return apiFetch<TeachingResponse>("/api/v1/teach/ask", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function sendFollowUp(payload: {
  session_id: string;
  action: FollowUpAction;
  topic_slug?: string;
  preferred_language?: LanguageCode;
}): Promise<TeachingResponse> {
  return apiFetch<TeachingResponse>("/api/v1/teach/followup", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function evaluateAnswer(payload: {
  session_id: string;
  question_asked: string;
  student_answer: string;
  topic_slug: string;
  expected_concepts: string[];
  preferred_language?: LanguageCode;
}): Promise<EvaluateAnswerResponse> {
  return apiFetch<EvaluateAnswerResponse>("/api/v1/teach/evaluate", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function synthesizeSpeech(payload: {
  text: string;
  language: LanguageCode;
  rate?: number;
  cue_id?: string;
}): Promise<SynthesizeResponse> {
  return apiFetch<SynthesizeResponse>("/api/v1/voice/synthesize", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function transcribeAudioBlob(
  blob: Blob,
  languageHint?: LanguageCode
): Promise<TranscriptionResponse> {
  const mime = (blob.type || "").toLowerCase();
  const ext = mime.includes("mp4") || mime.includes("m4a") ? "mp4" : mime.includes("ogg") ? "ogg" : mime.includes("wav") ? "wav" : "webm";
  const form = new FormData();
  form.append("audio", blob, `question.${ext}`);
  if (languageHint) {
    form.append("language_hint", languageHint);
  }
  return apiFetch<TranscriptionResponse>("/api/v1/voice/transcribe", {
    method: "POST",
    body: form,
  });
}

export async function generateQuiz(payload: {
  subject: string;
  topic_slug?: string;
  class_level: 6 | 7 | 8;
  language: LanguageCode;
  num_questions?: number;
}): Promise<QuizGenerateResponse> {
  return apiFetch<QuizGenerateResponse>("/api/v1/quiz/generate", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function submitQuiz(payload: {
  subject: string;
  topic_slug: string;
  topic_title: string;
  class_level: 6 | 7 | 8;
  language: LanguageCode;
  answers: Record<string, number>;
}): Promise<QuizSubmitResponse> {
  return apiFetch<QuizSubmitResponse>("/api/v1/quiz/submit", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchDashboardSummary(): Promise<DashboardSummaryResponse> {
  return apiFetch<DashboardSummaryResponse>("/api/v1/dashboard/summary");
}

export async function fetchCurriculumCatalog(): Promise<CurriculumTopicItem[]> {
  return apiFetch<CurriculumTopicItem[]>("/api/v1/dashboard/curriculum");
}

export async function generateExplainerVideo(payload: {
  question: string;
  subject: string;
  class_level: 6 | 7 | 8;
  explanation?: string;
  language: LanguageCode;
  narration_script?: string;
  visual_scenes?: Array<Record<string, unknown>>;
  force_regenerate?: boolean;
}): Promise<VideoJobResponse> {
  return apiFetch<VideoJobResponse>("/api/v1/video/generate", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchVideoJobStatus(jobId: string): Promise<VideoJobResponse> {
  return apiFetch<VideoJobResponse>(`/api/v1/video/jobs/${encodeURIComponent(jobId)}`);
}

export async function fetchHealthStatus(): Promise<HealthStatusResponse> {
  return apiFetch<HealthStatusResponse>("/health/ready");
}
