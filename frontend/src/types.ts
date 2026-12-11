export type LanguageCode = "en" | "kn" | "hi" | "te";

export type ExplanationMode =
  | "simple"
  | "detailed"
  | "real_world"
  | "technical"
  | "exam_prep"
  | "mathematical";

export interface StudentProfile {
  id: number;
  external_token: string;
  name: string;
  academic_level: string;
  educational_stream: string;
  subject_interests: string[];
  preferred_language: LanguageCode;
  explanation_style: ExplanationMode;
  voice_enabled: boolean;
  voice_speed: number;
  learning_preferences: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface ChapterInfo {
  id: string;
  title: string;
  page_start: number;
  page_end: number;
  summary: string;
  content: string;
  key_terms: string[];
  equations: string[];
}

export interface StudyMaterial {
  id: number;
  student_id: number;
  title: string;
  source_type: string;
  original_filename?: string | null;
  mime_type?: string | null;
  file_size_bytes?: number | null;
  source_url?: string | null;
  subject: string;
  extraction_status: "ready" | "partial" | "unreadable" | "error";
  extraction_message?: string | null;
  page_count: number;
  chapters: ChapterInfo[];
  key_concepts: string[];
  equations: string[];
  tables_summary: string[];
  created_at: string;
}

export interface LessonSection {
  id: number;
  order_index: number;
  heading: string;
  content: string;
  source_attribution: "uploaded_material" | "ai_explanation";
  key_terms: string[];
  visual_step_index: number;
  visual_highlight?: string | null;
}

export interface ConversationTurn {
  id: number;
  role: "student" | "ai";
  message: string;
  language: string;
  explanation_mode?: string | null;
  input_method: "text" | "voice";
  source_attribution?: string | null;
  created_at: string;
}

export interface VisualStep {
  step_index: number;
  label: string;
  highlight: string;
  caption: string;
  preset?: Record<string, number>;
}

export interface VisualPayload {
  visual_key: string;
  title: string;
  subject: string;
  visual_type: string;
  description: string;
  steps: VisualStep[];
  math_config?: Record<string, unknown> | null;
  video_resources: { title: string; url: string; source: string }[];
  accuracy_note: string;
}

export interface LessonData {
  id: number;
  student_id: number;
  material_id?: number | null;
  chapter_id?: string | null;
  topic: string;
  subject: string;
  language: LanguageCode;
  explanation_mode: ExplanationMode;
  title: string;
  summary: string;
  grounding_status: string;
  provider_used: string;
  is_fallback_ai: boolean;
  visual_key?: string | null;
  visual?: VisualPayload | null;
  vocabulary_bridge: { english: string; regional: string; meaning: string }[];
  check_understanding_prompt?: string | null;
  is_completed: boolean;
  sections: LessonSection[];
  conversations: ConversationTurn[];
  created_at: string;
  updated_at: string;
}

export interface QuizQuestion {
  id: number;
  question_type: string;
  difficulty: string;
  prompt: string;
  options: string[];
  expected_concepts: string[];
  grounded_in_material: boolean;
}

export interface AssessmentData {
  id: number;
  student_id: number;
  lesson_id?: number | null;
  topic: string;
  subject: string;
  assessment_type: string;
  language: string;
  status: string;
  score_percent?: number | null;
  understanding_score?: number | null;
  english_fluency_score?: number | null;
  feedback_summary?: string | null;
  questions: QuizQuestion[];
  created_at: string;
}

export interface AnswerEvaluation {
  question_id: number;
  is_correct: boolean;
  conceptual_score: number;
  correct_answer: string;
  feedback: string;
  explanation: string;
  detected_misconception?: string | null;
  follow_up_question?: string | null;
  recommended_prerequisite?: string | null;
  assessment_score_percent?: number | null;
}

export interface TeachBackResult {
  assessment_id: number;
  topic: string;
  understanding_score: number;
  english_fluency_score?: number | null;
  concepts_covered: string[];
  missing_concepts: string[];
  logical_flow_feedback: string;
  application_feedback: string;
  supportive_feedback: string;
  improvement_tips: string[];
  provider_used: string;
  is_fallback_ai: boolean;
}

export interface LanguageBridgePrompt {
  topic: string;
  source_language: string;
  intro_message: string;
  key_terms: { english: string; regional: string; meaning: string }[];
  sentence_frames: string[];
  practice_prompt: string;
}

export interface LanguageBridgeEval {
  assessment_id: number;
  subject_understanding_score: number;
  english_communication_score: number;
  subject_feedback: string;
  english_feedback: string;
  polished_academic_example: string;
  terms_used_well: string[];
  suggested_terms: string[];
}

export interface DashboardData {
  student: StudentProfile;
  total_topics_studied: number;
  completed_lessons: number;
  total_materials: number;
  average_mastery: number;
  recent_lessons: {
    id: number;
    title: string;
    topic: string;
    subject: string;
    language: string;
    explanation_mode: string;
    updated_at: string;
  }[];
  weak_topics: { topic: string; subject: string; mastery_score: number; confidence_level: string }[];
  strong_topics: { topic: string; subject: string; mastery_score: number; confidence_level: string }[];
  due_revisions: {
    id: number;
    topic: string;
    subject: string;
    reason: string;
    recommended_approach: string;
    status: string;
    due_at: string;
  }[];
  active_misconceptions: {
    id: number;
    topic: string;
    subject: string;
    description: string;
    correction_hint: string;
    occurrence_count: number;
  }[];
  recommended_next_topics: { topic: string; subject: string; level: string }[];
}

export interface AnalyticsData {
  overview: {
    total_topics_studied: number;
    total_lessons: number;
    completed_lessons: number;
    quizzes_taken: number;
    average_quiz_score?: number | null;
    teach_backs_completed: number;
    average_mastery: number;
  };
  concept_mastery: {
    topic: string;
    subject: string;
    mastery_score: number;
    lesson_views: number;
    quiz_accuracy?: number | null;
    teach_back_score?: number | null;
    application_score?: number | null;
    confidence_level: string;
    last_practiced_at: string;
  }[];
  strong_topics: AnalyticsData["concept_mastery"];
  topics_needing_revision: AnalyticsData["concept_mastery"];
  repeated_misconceptions: {
    id: number;
    topic: string;
    subject: string;
    description: string;
    correction_hint: string;
    occurrence_count: number;
    resolved: boolean;
  }[];
  teach_back_results: {
    id: number;
    topic: string;
    subject: string;
    understanding_score?: number | null;
    english_fluency_score?: number | null;
    feedback_summary?: string | null;
    created_at: string;
  }[];
  learning_history: {
    id: number;
    event_type: string;
    subject: string;
    topic: string;
    language: string;
    created_at: string;
  }[];
  revision_reminders: {
    id: number;
    topic: string;
    subject: string;
    reason: string;
    recommended_approach: string;
    interval_days: number;
    status: string;
    due_at: string;
  }[];
  progress_over_time: { date: string; topic: string; type: string; score: number }[];
}

export interface KnowledgeTrack {
  subject: string;
  nodes: {
    id: string;
    label: string;
    subject: string;
    level: string;
    prerequisites: string[];
    mastery_score: number | null;
    status: "not_started" | "needs_review" | "building" | "strong";
  }[];
  edges: { from: string; to: string }[];
}
