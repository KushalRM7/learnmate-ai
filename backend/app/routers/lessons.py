"""AI Teaching Workspace endpoints: lessons, mode/language switching, follow-ups, and synchronized visuals."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    Conversation,
    Lesson,
    LessonSection,
    StudentProfile,
    UploadedMaterial,
)
from app.routers.deps import get_current_student
from app.schemas import (
    FollowUpRequest,
    FollowUpResponse,
    LessonGenerateRequest,
    LessonModeSwitchRequest,
    LessonResponse,
)
from app.services.ai_teaching_service import answer_follow_up_question, generate_structured_lesson
from app.services.document_service import find_chapter_context
from app.services.language_service import normalize_language
from app.services.learning_analytics_service import record_learning_event, update_concept_mastery
from app.services.visual_service import select_visual_for_topic

router = APIRouter(prefix="/api/lessons", tags=["lessons"])


def _serialize_lesson(lesson: Lesson) -> LessonResponse:
    visual = select_visual_for_topic(lesson.topic, lesson.subject)
    return LessonResponse(
        id=lesson.id,
        student_id=lesson.student_id,
        material_id=lesson.material_id,
        chapter_id=lesson.chapter_id,
        topic=lesson.topic,
        subject=lesson.subject,
        language=lesson.language,
        explanation_mode=lesson.explanation_mode,
        title=lesson.title,
        summary=lesson.summary,
        grounding_status=lesson.grounding_status,
        provider_used=lesson.provider_used,
        is_fallback_ai=lesson.provider_used == "development_fallback",
        visual_key=lesson.visual_key or visual["visual_key"],
        visual=visual,
        vocabulary_bridge=lesson.vocabulary_bridge or [],
        check_understanding_prompt=lesson.check_understanding_prompt,
        is_completed=lesson.is_completed,
        sections=lesson.sections,
        conversations=lesson.conversations,
        created_at=lesson.created_at,
        updated_at=lesson.updated_at,
    )


def _load_material_excerpt(db: Session, student_id: int, material_id: int | None, chapter_id: str | None, topic: str):
    if not material_id:
        return "", ""
    mat = (
        db.query(UploadedMaterial)
        .filter(UploadedMaterial.id == material_id, UploadedMaterial.student_id == student_id)
        .first()
    )
    if not mat or not mat.documents:
        return "", ""
    doc = mat.documents[0]
    _, excerpt = find_chapter_context(doc.chapters or [], chapter_id, topic)
    if not excerpt:
        excerpt = (doc.raw_text or "")[:4000]
    return excerpt, mat.title


@router.get("", response_model=List[LessonResponse])
def list_lessons(
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    lessons = (
        db.query(Lesson)
        .filter(Lesson.student_id == student.id)
        .order_by(Lesson.updated_at.desc())
        .all()
    )
    return [_serialize_lesson(l) for l in lessons]


@router.post("/generate", response_model=LessonResponse)
def create_or_generate_lesson(
    payload: LessonGenerateRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    lang = normalize_language(payload.language or student.preferred_language)
    mode = payload.explanation_mode or student.explanation_style or "simple"
    excerpt, mat_title = _load_material_excerpt(db, student.id, payload.material_id, payload.chapter_id, payload.topic)

    generated = generate_structured_lesson(
        topic=payload.topic.strip(),
        subject=payload.subject,
        language=lang,
        explanation_mode=mode,
        student_level=student.academic_level,
        material_excerpt=excerpt,
        material_title=mat_title,
    )

    lesson = Lesson(
        student_id=student.id,
        material_id=payload.material_id,
        chapter_id=payload.chapter_id,
        topic=payload.topic.strip(),
        subject=payload.subject,
        language=lang,
        explanation_mode=mode,
        title=generated["title"],
        summary=generated["summary"],
        grounding_status=generated["grounding_status"],
        provider_used=generated["provider_used"],
        visual_key=generated.get("visual_key"),
        vocabulary_bridge=generated.get("vocabulary_bridge", []),
        check_understanding_prompt=generated.get("check_understanding_prompt"),
    )
    db.add(lesson)
    db.flush()

    for sec in generated["sections"]:
        db.add(
            LessonSection(
                lesson_id=lesson.id,
                order_index=sec["order_index"],
                heading=sec["heading"],
                content=sec["content"],
                source_attribution=sec["source_attribution"],
                key_terms=sec.get("key_terms", []),
                visual_step_index=sec.get("visual_step_index", 0),
                visual_highlight=sec.get("visual_highlight"),
            )
        )

    db.commit()
    db.refresh(lesson)

    update_concept_mastery(db, student.id, lesson.subject, lesson.topic, lesson_viewed=True)
    record_learning_event(
        db,
        student.id,
        "lesson_started",
        lesson.subject,
        lesson.topic,
        lang,
        {"mode": mode, "material_id": payload.material_id},
    )

    return _serialize_lesson(lesson)


@router.get("/{lesson_id}", response_model=LessonResponse)
def get_lesson(
    lesson_id: int,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id, Lesson.student_id == student.id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")
    return _serialize_lesson(lesson)


@router.post("/{lesson_id}/switch", response_model=LessonResponse)
def switch_lesson_mode_or_language(
    lesson_id: int,
    payload: LessonModeSwitchRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id, Lesson.student_id == student.id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")

    new_lang = normalize_language(payload.language or lesson.language)
    new_mode = payload.explanation_mode or lesson.explanation_mode
    excerpt, mat_title = _load_material_excerpt(db, student.id, lesson.material_id, lesson.chapter_id, lesson.topic)

    generated = generate_structured_lesson(
        topic=lesson.topic,
        subject=lesson.subject,
        language=new_lang,
        explanation_mode=new_mode,
        student_level=student.academic_level,
        material_excerpt=excerpt,
        material_title=mat_title,
    )

    lesson.language = new_lang
    lesson.explanation_mode = new_mode
    lesson.title = generated["title"]
    lesson.summary = generated["summary"]
    lesson.grounding_status = generated["grounding_status"]
    lesson.provider_used = generated["provider_used"]
    lesson.vocabulary_bridge = generated.get("vocabulary_bridge", [])
    lesson.check_understanding_prompt = generated.get("check_understanding_prompt")

    # Replace sections cleanly with the new mode/language sections while preserving conversation history
    db.query(LessonSection).filter(LessonSection.lesson_id == lesson.id).delete()
    for sec in generated["sections"]:
        db.add(
            LessonSection(
                lesson_id=lesson.id,
                order_index=sec["order_index"],
                heading=sec["heading"],
                content=sec["content"],
                source_attribution=sec["source_attribution"],
                key_terms=sec.get("key_terms", []),
                visual_step_index=sec.get("visual_step_index", 0),
                visual_highlight=sec.get("visual_highlight"),
            )
        )

    db.commit()
    db.refresh(lesson)
    return _serialize_lesson(lesson)


@router.post("/{lesson_id}/ask", response_model=FollowUpResponse)
def ask_follow_up(
    lesson_id: int,
    payload: FollowUpRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id, Lesson.student_id == student.id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")

    lang = normalize_language(payload.language or lesson.language)
    mode = payload.explanation_mode or lesson.explanation_mode
    excerpt, _ = _load_material_excerpt(db, student.id, lesson.material_id, lesson.chapter_id, lesson.topic)

    history = [{"role": c.role, "message": c.message} for c in lesson.conversations[-8:]]
    ai_ans = answer_follow_up_question(
        question=payload.question.strip(),
        topic=lesson.topic,
        subject=lesson.subject,
        preferred_language=lang,
        explanation_mode=mode,
        material_excerpt=excerpt,
        recent_history=history,
    )

    student_turn = Conversation(
        lesson_id=lesson.id,
        student_id=student.id,
        role="student",
        message=payload.question.strip(),
        language=ai_ans["detected_language"],
        explanation_mode=mode,
        input_method=payload.input_method,
    )
    db.add(student_turn)
    db.flush()

    ai_turn = Conversation(
        lesson_id=lesson.id,
        student_id=student.id,
        role="ai",
        message=ai_ans["reply"],
        language=ai_ans["detected_language"],
        explanation_mode=mode,
        input_method="text",
        source_attribution=ai_ans["source_attribution"],
    )
    db.add(ai_turn)
    db.commit()
    db.refresh(student_turn)
    db.refresh(ai_turn)

    record_learning_event(
        db,
        student.id,
        "question_asked",
        lesson.subject,
        lesson.topic,
        ai_ans["detected_language"],
        {"input_method": payload.input_method},
    )

    return FollowUpResponse(
        student_turn=student_turn,
        ai_turn=ai_turn,
        detected_language=ai_ans["detected_language"],
        visual=ai_ans.get("visual"),
        provider_used=ai_ans["provider_used"],
        is_fallback_ai=ai_ans["is_fallback_ai"],
    )


@router.post("/{lesson_id}/complete")
def mark_lesson_complete(
    lesson_id: int,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id, Lesson.student_id == student.id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")
    lesson.is_completed = True
    db.commit()
    return {"id": lesson.id, "is_completed": True}
