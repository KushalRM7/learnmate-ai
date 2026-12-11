import type {
  AnalyticsData,
  AnswerEvaluation,
  AssessmentData,
  DashboardData,
  ExplanationMode,
  KnowledgeTrack,
  LanguageBridgeEval,
  LanguageBridgePrompt,
  LanguageCode,
  LessonData,
  StudentProfile,
  StudyMaterial,
  TeachBackResult,
} from "./types";

const TOKEN_KEY = "learnmate_student_token";
const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearStoredToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (token) {
    headers.set("X-Student-Token", token);
  }
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    const rawText = await res.text();
    try {
      const errJson = JSON.parse(rawText);
      detail = errJson.detail || detail;
    } catch {
      if (res.status >= 500 && !rawText.trim()) {
        detail =
          "Cannot reach LEARNMATE backend on http://127.0.0.1:8000. Please start the backend server (run start_dev.bat or uvicorn app.main:app --port 8000).";
      }
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () =>
    apiRequest<{
      status: string;
      ai_provider: string;
      is_fallback_ai: boolean;
      database_backend: string;
    }>("/api/health"),

  speechCapabilities: () =>
    apiRequest<{
      speech: {
        active_provider: string;
        honest_capability_notice: string;
        languages: {
          code: LanguageCode;
          name: string;
          bcp47: string;
          browser_stt_note: string;
          browser_tts_note: string;
          mixed_language_support: string;
        }[];
      };
    }>("/api/speech/capabilities"),

  onboardStudent: async (payload: {
    name: string;
    academic_level: string;
    educational_stream: string;
    subject_interests: string[];
    preferred_language: LanguageCode;
    explanation_style: ExplanationMode;
    voice_enabled: boolean;
    voice_speed: number;
  }) => {
    const profile = await apiRequest<StudentProfile>("/api/students/onboard", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setStoredToken(profile.external_token);
    return profile;
  },

  getMe: () => apiRequest<StudentProfile>("/api/students/me"),

  updateMe: (payload: Partial<StudentProfile>) =>
    apiRequest<StudentProfile>("/api/students/me", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  listMaterials: (subject?: string, q?: string) => {
    const params = new URLSearchParams();
    if (subject && subject !== "All") params.set("subject", subject);
    if (q) params.set("q", q);
    const qs = params.toString();
    return apiRequest<StudyMaterial[]>(`/api/materials${qs ? `?${qs}` : ""}`);
  },

  uploadMaterial: (file: File, title: string, subject: string) => {
    const fd = new FormData();
    fd.append("file", file);
    fd.append("title", title);
    fd.append("subject", subject);
    return apiRequest<StudyMaterial>("/api/materials/upload", {
      method: "POST",
      body: fd,
    });
  },

  addUrlMaterial: (url: string, title: string, subject: string) =>
    apiRequest<StudyMaterial>("/api/materials/url", {
      method: "POST",
      body: JSON.stringify({ url, title, subject }),
    }),

  addTopicMaterial: (title: string, topic: string, subject: string, notes: string) =>
    apiRequest<StudyMaterial>("/api/materials/topic", {
      method: "POST",
      body: JSON.stringify({ title, topic, subject, notes }),
    }),

  deleteMaterial: (id: number) =>
    apiRequest<{ deleted: boolean }>(`/api/materials/${id}`, { method: "DELETE" }),

  listLessons: () => apiRequest<LessonData[]>("/api/lessons"),

  generateLesson: (payload: {
    topic: string;
    subject: string;
    language: LanguageCode;
    explanation_mode: ExplanationMode;
    material_id?: number | null;
    chapter_id?: string | null;
  }) =>
    apiRequest<LessonData>("/api/lessons/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getLesson: (id: number) => apiRequest<LessonData>(`/api/lessons/${id}`),

  switchLesson: (id: number, payload: { language?: LanguageCode; explanation_mode?: ExplanationMode }) =>
    apiRequest<LessonData>(`/api/lessons/${id}/switch`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  askFollowUp: (
    id: number,
    payload: { question: string; language?: LanguageCode; explanation_mode?: ExplanationMode; input_method: "text" | "voice" }
  ) =>
    apiRequest<{
      student_turn: LessonData["conversations"][number];
      ai_turn: LessonData["conversations"][number];
      detected_language: LanguageCode;
      visual?: LessonData["visual"];
      is_fallback_ai: boolean;
    }>(`/api/lessons/${id}/ask`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  completeLesson: (id: number) =>
    apiRequest<{ id: number; is_completed: boolean }>(`/api/lessons/${id}/complete`, { method: "POST" }),

  createQuiz: (payload: {
    lesson_id?: number | null;
    topic: string;
    subject: string;
    language: LanguageCode;
    num_questions?: number;
  }) =>
    apiRequest<AssessmentData>("/api/assessments/quiz", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  submitAnswer: (
    assessmentId: number,
    payload: { question_id: number; student_response: string; input_method: "text" | "voice"; language: LanguageCode }
  ) =>
    apiRequest<AnswerEvaluation>(`/api/assessments/${assessmentId}/answer`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  submitTeachBack: (payload: {
    lesson_id?: number | null;
    topic: string;
    subject: string;
    language: LanguageCode;
    student_explanation: string;
    input_method: "text" | "voice";
  }) =>
    apiRequest<TeachBackResult>("/api/assessments/teach-back", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  startLanguageBridge: (payload: { topic: string; subject: string; source_language: LanguageCode }) =>
    apiRequest<LanguageBridgePrompt>("/api/assessments/language-bridge/start", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  evaluateLanguageBridge: (payload: {
    topic: string;
    subject: string;
    source_language: LanguageCode;
    student_english_explanation: string;
    input_method: "text" | "voice";
  }) =>
    apiRequest<LanguageBridgeEval>("/api/assessments/language-bridge/evaluate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getDashboard: () => apiRequest<DashboardData>("/api/analytics/dashboard"),

  getAnalytics: () => apiRequest<AnalyticsData>("/api/analytics/overview"),

  getKnowledgeMap: (topic?: string, subject?: string) => {
    const params = new URLSearchParams();
    if (topic) params.set("topic", topic);
    if (subject) params.set("subject", subject);
    const qs = params.toString();
    return apiRequest<{
      tracks: KnowledgeTrack[];
      prerequisite_hint?: { subject: string; current_topic: string; prerequisite: string; message: string } | null;
    }>(`/api/analytics/knowledge-map${qs ? `?${qs}` : ""}`);
  },

  completeRevision: (scheduleId: number) =>
    apiRequest<{ id: number; status: string }>(`/api/analytics/revisions/${scheduleId}/complete`, { method: "POST" }),
};
