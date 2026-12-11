from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    external_token = Column(String(64), unique=True, index=True, nullable=False)
    display_name = Column(String(120), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    academic_level = Column(String(64), nullable=False, default="School")
    educational_stream = Column(String(120), nullable=False, default="Mathematics and Science")
    subject_interests = Column(JSON, nullable=False, default=list)
    preferred_language = Column(String(32), nullable=False, default="en")
    explanation_style = Column(String(32), nullable=False, default="simple")
    voice_enabled = Column(Boolean, nullable=False, default=True)
    voice_speed = Column(Float, nullable=False, default=1.0)
    learning_preferences = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="profile")
    materials = relationship("UploadedMaterial", back_populates="student", cascade="all, delete-orphan")
    lessons = relationship("Lesson", back_populates="student", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="student", cascade="all, delete-orphan")
    mastery_records = relationship("ConceptMastery", back_populates="student", cascade="all, delete-orphan")
    misconceptions = relationship("Misconception", back_populates="student", cascade="all, delete-orphan")
    history = relationship("LearningHistory", back_populates="student", cascade="all, delete-orphan")
    revision_schedules = relationship("RevisionSchedule", back_populates="student", cascade="all, delete-orphan")


class UploadedMaterial(Base):
    __tablename__ = "uploaded_materials"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    source_type = Column(String(32), nullable=False)  # pdf, image, url, topic
    original_filename = Column(String(255), nullable=True)
    mime_type = Column(String(128), nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    storage_path = Column(String(512), nullable=True)
    source_url = Column(String(1024), nullable=True)
    subject = Column(String(64), nullable=False, default="General")
    extraction_status = Column(String(32), nullable=False, default="ready")  # ready, partial, unreadable, error
    extraction_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="materials")
    documents = relationship("Document", back_populates="material", cascade="all, delete-orphan")
    lessons = relationship("Lesson", back_populates="material")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    material_id = Column(Integer, ForeignKey("uploaded_materials.id", ondelete="CASCADE"), nullable=False, index=True)
    page_count = Column(Integer, nullable=False, default=1)
    raw_text = Column(Text, nullable=False, default="")
    chapters = Column(JSON, nullable=False, default=list)  # [{id, title, page_start, page_end, summary, content, key_terms, equations}]
    key_concepts = Column(JSON, nullable=False, default=list)
    equations = Column(JSON, nullable=False, default=list)
    tables_summary = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    material = relationship("UploadedMaterial", back_populates="documents")


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    material_id = Column(Integer, ForeignKey("uploaded_materials.id", ondelete="SET NULL"), nullable=True)
    chapter_id = Column(String(64), nullable=True)
    topic = Column(String(255), nullable=False)
    subject = Column(String(64), nullable=False, default="Physics")
    language = Column(String(32), nullable=False, default="en")
    explanation_mode = Column(String(32), nullable=False, default="simple")
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False, default="")
    grounding_status = Column(String(32), nullable=False, default="general")  # uploaded_material, hybrid, general
    provider_used = Column(String(64), nullable=False, default="fallback")
    visual_key = Column(String(64), nullable=True)
    vocabulary_bridge = Column(JSON, nullable=False, default=list)
    check_understanding_prompt = Column(Text, nullable=True)
    is_completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="lessons")
    material = relationship("UploadedMaterial", back_populates="lessons")
    sections = relationship("LessonSection", back_populates="lesson", cascade="all, delete-orphan", order_by="LessonSection.order_index")
    conversations = relationship("Conversation", back_populates="lesson", cascade="all, delete-orphan", order_by="Conversation.created_at")
    assessments = relationship("Assessment", back_populates="lesson", cascade="all, delete-orphan")


class LessonSection(Base):
    __tablename__ = "lesson_sections"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False, index=True)
    order_index = Column(Integer, nullable=False, default=0)
    heading = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    source_attribution = Column(String(64), nullable=False, default="ai_explanation")  # uploaded_material, ai_explanation
    key_terms = Column(JSON, nullable=False, default=list)
    visual_step_index = Column(Integer, nullable=False, default=0)
    visual_highlight = Column(String(128), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    lesson = relationship("Lesson", back_populates="sections")


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(16), nullable=False)  # student, ai
    message = Column(Text, nullable=False)
    language = Column(String(32), nullable=False, default="en")
    explanation_mode = Column(String(32), nullable=True)
    input_method = Column(String(16), nullable=False, default="text")  # text, voice
    source_attribution = Column(String(64), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    lesson = relationship("Lesson", back_populates="conversations")


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    topic = Column(String(255), nullable=False)
    subject = Column(String(64), nullable=False, default="General")
    assessment_type = Column(String(32), nullable=False, default="quiz")  # quiz, teach_back, language_bridge
    language = Column(String(32), nullable=False, default="en")
    status = Column(String(32), nullable=False, default="in_progress")  # in_progress, completed
    score_percent = Column(Float, nullable=True)
    understanding_score = Column(Float, nullable=True)
    english_fluency_score = Column(Float, nullable=True)
    feedback_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    student = relationship("StudentProfile", back_populates="assessments")
    lesson = relationship("Lesson", back_populates="assessments")
    questions = relationship("QuizQuestion", back_populates="assessment", cascade="all, delete-orphan")
    answers = relationship("StudentAnswer", back_populates="assessment", cascade="all, delete-orphan")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    question_type = Column(String(32), nullable=False)  # mcq, short_answer, conceptual, application
    difficulty = Column(String(32), nullable=False, default="medium")
    prompt = Column(Text, nullable=False)
    options = Column(JSON, nullable=False, default=list)
    correct_answer = Column(Text, nullable=False)
    expected_concepts = Column(JSON, nullable=False, default=list)
    explanation = Column(Text, nullable=False)
    grounded_in_material = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    assessment = relationship("Assessment", back_populates="questions")
    answers = relationship("StudentAnswer", back_populates="question", cascade="all, delete-orphan")


class StudentAnswer(Base):
    __tablename__ = "student_answers"

    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("quiz_questions.id", ondelete="CASCADE"), nullable=True)
    student_response = Column(Text, nullable=False)
    input_method = Column(String(16), nullable=False, default="text")
    language = Column(String(32), nullable=False, default="en")
    is_correct = Column(Boolean, nullable=True)
    conceptual_score = Column(Float, nullable=False, default=0.0)
    english_fluency_score = Column(Float, nullable=True)
    feedback = Column(Text, nullable=False)
    detected_misconception = Column(Text, nullable=True)
    follow_up_question = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    assessment = relationship("Assessment", back_populates="answers")
    question = relationship("QuizQuestion", back_populates="answers")


class ConceptMastery(Base):
    __tablename__ = "concept_mastery"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    subject = Column(String(64), nullable=False)
    topic = Column(String(255), nullable=False, index=True)
    mastery_score = Column(Float, nullable=False, default=0.0)  # 0 to 100 multi-evidence estimate
    lesson_views = Column(Integer, nullable=False, default=0)
    quiz_accuracy = Column(Float, nullable=True)
    teach_back_score = Column(Float, nullable=True)
    application_score = Column(Float, nullable=True)
    confidence_level = Column(String(32), nullable=False, default="building")  # exploring, building, steady, strong
    last_practiced_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="mastery_records")


class Misconception(Base):
    __tablename__ = "misconceptions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    subject = Column(String(64), nullable=False)
    topic = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    correction_hint = Column(Text, nullable=False)
    occurrence_count = Column(Integer, nullable=False, default=1)
    resolved = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="misconceptions")


class LearningHistory(Base):
    __tablename__ = "learning_history"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(64), nullable=False)  # lesson_started, question_asked, quiz_completed, teach_back, language_bridge, material_uploaded
    subject = Column(String(64), nullable=False, default="General")
    topic = Column(String(255), nullable=False)
    language = Column(String(32), nullable=False, default="en")
    details = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="history")


class RevisionSchedule(Base):
    __tablename__ = "revision_schedules"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("student_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    subject = Column(String(64), nullable=False)
    topic = Column(String(255), nullable=False)
    reason = Column(Text, nullable=False)
    recommended_approach = Column(String(64), nullable=False, default="real_world")
    interval_days = Column(Integer, nullable=False, default=1)
    ease_factor = Column(Float, nullable=False, default=2.5)
    due_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_count = Column(Integer, nullable=False, default=0)
    status = Column(String(32), nullable=False, default="due")  # due, upcoming, completed
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    student = relationship("StudentProfile", back_populates="revision_schedules")
