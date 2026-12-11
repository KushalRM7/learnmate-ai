from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ---------- Student & Onboarding ----------
class StudentCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    academic_level: str = Field(default="School")  # School, PU, Undergraduate, Postgraduate, Engineering, Medical, Competitive
    educational_stream: str = Field(default="Mathematics and Science")
    subject_interests: List[str] = Field(default_factory=lambda: ["Mathematics", "Science"])
    preferred_language: str = Field(default="en")  # kn, en, hi, te
    explanation_style: str = Field(default="simple")  # simple, detailed, real_world, technical, exam_prep, mathematical
    voice_enabled: bool = True
    voice_speed: float = 1.0
    learning_preferences: Dict[str, Any] = Field(default_factory=dict)


class StudentUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    academic_level: Optional[str] = None
    educational_stream: Optional[str] = None
    subject_interests: Optional[List[str]] = None
    preferred_language: Optional[str] = None
    explanation_style: Optional[str] = None
    voice_enabled: Optional[bool] = None
    voice_speed: Optional[float] = None
    learning_preferences: Optional[Dict[str, Any]] = None


class StudentResponse(BaseModel):
    id: int
    external_token: str
    name: str
    academic_level: str
    educational_stream: str
    subject_interests: List[str]
    preferred_language: str
    explanation_style: str
    voice_enabled: bool
    voice_speed: float
    learning_preferences: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- Documents & Materials ----------
class ChapterInfo(BaseModel):
    id: str
    title: str
    page_start: int = 1
    page_end: int = 1
    summary: str = ""
    content: str = ""
    key_terms: List[str] = Field(default_factory=list)
    equations: List[str] = Field(default_factory=list)


class MaterialUrlRequest(BaseModel):
    title: Optional[str] = None
    url: str
    subject: str = "General"


class MaterialTopicRequest(BaseModel):
    title: str
    topic: str
    subject: str = "General"
    notes: str = ""


class MaterialResponse(BaseModel):
    id: int
    student_id: int
    title: str
    source_type: str
    original_filename: Optional[str] = None
    mime_type: Optional[str] = None
    file_size_bytes: Optional[int] = None
    source_url: Optional[str] = None
    subject: str
    extraction_status: str
    extraction_message: Optional[str] = None
    page_count: int = 1
    chapters: List[ChapterInfo] = Field(default_factory=list)
    key_concepts: List[str] = Field(default_factory=list)
    equations: List[str] = Field(default_factory=list)
    tables_summary: List[str] = Field(default_factory=list)
    created_at: datetime


# ---------- Teaching & Visual Intelligence ----------
class LessonGenerateRequest(BaseModel):
    topic: str
    subject: str = "Physics"
    language: str = "en"
    explanation_mode: str = "simple"
    material_id: Optional[int] = None
    chapter_id: Optional[str] = None


class LessonSectionResponse(BaseModel):
    id: int
    order_index: int
    heading: str
    content: str
    source_attribution: str
    key_terms: List[str]
    visual_step_index: int
    visual_highlight: Optional[str] = None

    model_config = {"from_attributes": True}


class ConversationTurnResponse(BaseModel):
    id: int
    role: str
    message: str
    language: str
    explanation_mode: Optional[str] = None
    input_method: str
    source_attribution: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class VisualPayload(BaseModel):
    visual_key: str
    title: str
    subject: str
    visual_type: str  # simulation, graph, molecular_3d, algorithm, concept_diagram
    description: str
    steps: List[Dict[str, Any]] = Field(default_factory=list)
    math_config: Optional[Dict[str, Any]] = None
    video_resources: List[Dict[str, str]] = Field(default_factory=list)
    accuracy_note: str = ""


class LessonResponse(BaseModel):
    id: int
    student_id: int
    material_id: Optional[int] = None
    chapter_id: Optional[str] = None
    topic: str
    subject: str
    language: str
    explanation_mode: str
    title: str
    summary: str
    grounding_status: str
    provider_used: str
    is_fallback_ai: bool = False
    visual_key: Optional[str] = None
    visual: Optional[VisualPayload] = None
    vocabulary_bridge: List[Dict[str, str]] = Field(default_factory=list)
    check_understanding_prompt: Optional[str] = None
    is_completed: bool
    sections: List[LessonSectionResponse] = Field(default_factory=list)
    conversations: List[ConversationTurnResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class FollowUpRequest(BaseModel):
    question: str = Field(..., min_length=1)
    language: Optional[str] = None
    explanation_mode: Optional[str] = None
    input_method: str = "text"


class FollowUpResponse(BaseModel):
    student_turn: ConversationTurnResponse
    ai_turn: ConversationTurnResponse
    detected_language: str
    visual: Optional[VisualPayload] = None
    provider_used: str
    is_fallback_ai: bool = False


class LessonModeSwitchRequest(BaseModel):
    language: Optional[str] = None
    explanation_mode: Optional[str] = None


# ---------- Assessments, Teach Me Back, Language Bridge ----------
class QuizGenerateRequest(BaseModel):
    lesson_id: Optional[int] = None
    topic: str
    subject: str = "General"
    language: str = "en"
    difficulty: str = "adaptive"
    num_questions: int = 4


class QuizQuestionResponse(BaseModel):
    id: int
    question_type: str
    difficulty: str
    prompt: str
    options: List[str] = Field(default_factory=list)
    expected_concepts: List[str] = Field(default_factory=list)
    grounded_in_material: bool = False

    model_config = {"from_attributes": True}


class AssessmentResponse(BaseModel):
    id: int
    student_id: int
    lesson_id: Optional[int] = None
    topic: str
    subject: str
    assessment_type: str
    language: str
    status: str
    score_percent: Optional[float] = None
    understanding_score: Optional[float] = None
    english_fluency_score: Optional[float] = None
    feedback_summary: Optional[str] = None
    questions: List[QuizQuestionResponse] = Field(default_factory=list)
    created_at: datetime


class AnswerSubmitRequest(BaseModel):
    question_id: int
    student_response: str = Field(..., min_length=1)
    input_method: str = "text"
    language: str = "en"


class AnswerEvaluationResponse(BaseModel):
    question_id: int
    is_correct: bool
    conceptual_score: float
    correct_answer: str
    feedback: str
    explanation: str
    detected_misconception: Optional[str] = None
    follow_up_question: Optional[str] = None
    recommended_prerequisite: Optional[str] = None
    assessment_score_percent: Optional[float] = None


class TeachBackRequest(BaseModel):
    lesson_id: Optional[int] = None
    topic: str
    subject: str = "General"
    language: str = "en"
    student_explanation: str = Field(..., min_length=3)
    input_method: str = "text"


class TeachBackResponse(BaseModel):
    assessment_id: int
    topic: str
    understanding_score: float
    english_fluency_score: Optional[float] = None
    concepts_covered: List[str]
    missing_concepts: List[str]
    logical_flow_feedback: str
    application_feedback: str
    supportive_feedback: str
    improvement_tips: List[str]
    provider_used: str
    is_fallback_ai: bool = False


class LanguageBridgeStartRequest(BaseModel):
    topic: str
    subject: str = "General"
    source_language: str = "kn"
    lesson_id: Optional[int] = None


class LanguageBridgePromptResponse(BaseModel):
    topic: str
    source_language: str
    intro_message: str
    key_terms: List[Dict[str, str]]
    sentence_frames: List[str]
    practice_prompt: str


class LanguageBridgeEvaluateRequest(BaseModel):
    topic: str
    subject: str = "General"
    source_language: str = "kn"
    student_english_explanation: str = Field(..., min_length=3)
    input_method: str = "text"


class LanguageBridgeEvaluateResponse(BaseModel):
    assessment_id: int
    subject_understanding_score: float
    english_communication_score: float
    subject_feedback: str
    english_feedback: str
    polished_academic_example: str
    terms_used_well: List[str]
    suggested_terms: List[str]


# ---------- Analytics, Revision & Knowledge Map ----------
class DashboardResponse(BaseModel):
    student: StudentResponse
    total_topics_studied: int
    completed_lessons: int
    total_materials: int
    average_mastery: float
    recent_lessons: List[Dict[str, Any]]
    weak_topics: List[Dict[str, Any]]
    strong_topics: List[Dict[str, Any]]
    due_revisions: List[Dict[str, Any]]
    active_misconceptions: List[Dict[str, Any]]
    recommended_next_topics: List[Dict[str, Any]]


class AnalyticsResponse(BaseModel):
    overview: Dict[str, Any]
    concept_mastery: List[Dict[str, Any]]
    strong_topics: List[Dict[str, Any]]
    topics_needing_revision: List[Dict[str, Any]]
    repeated_misconceptions: List[Dict[str, Any]]
    teach_back_results: List[Dict[str, Any]]
    learning_history: List[Dict[str, Any]]
    revision_reminders: List[Dict[str, Any]]
    progress_over_time: List[Dict[str, Any]]
