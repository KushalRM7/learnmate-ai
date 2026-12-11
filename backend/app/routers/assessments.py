"""Assessment, Teach Me Back, and Language Bridge endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Assessment, Lesson, QuizQuestion, StudentProfile, UploadedMaterial
from app.routers.deps import get_current_student
from app.schemas import (
    AnswerEvaluationResponse,
    AnswerSubmitRequest,
    AssessmentResponse,
    LanguageBridgeEvaluateRequest,
    LanguageBridgeEvaluateResponse,
    LanguageBridgePromptResponse,
    LanguageBridgeStartRequest,
    QuizGenerateRequest,
    TeachBackRequest,
    TeachBackResponse,
)
from app.services.assessment_service import (
    evaluate_student_answer,
    evaluate_teach_back,
    generate_adaptive_quiz,
)
from app.services.language_service import build_language_bridge_prompt, evaluate_language_bridge
from app.services.learning_analytics_service import record_learning_event, update_concept_mastery

router = APIRouter(prefix="/api/assessments", tags=["assessments"])


@router.get("", response_model=List[AssessmentResponse])
def list_assessments(
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    items = (
        db.query(Assessment)
        .filter(Assessment.student_id == student.id)
        .order_by(Assessment.created_at.desc())
        .limit(20)
        .all()
    )
    return items


@router.post("/quiz", response_model=AssessmentResponse)
def create_quiz(
    payload: QuizGenerateRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    lesson = None
    material_excerpt = ""
    if payload.lesson_id:
        lesson = db.query(Lesson).filter(Lesson.id == payload.lesson_id, Lesson.student_id == student.id).first()
        if lesson and lesson.material_id:
            mat = (
                db.query(UploadedMaterial)
                .filter(UploadedMaterial.id == lesson.material_id, UploadedMaterial.student_id == student.id)
                .first()
            )
            if mat and mat.documents:
                material_excerpt = mat.documents[0].raw_text or ""

    assessment = generate_adaptive_quiz(
        db=db,
        student_id=student.id,
        topic=payload.topic,
        subject=payload.subject,
        language=payload.language or student.preferred_language,
        difficulty=payload.difficulty,
        num_questions=max(1, min(8, payload.num_questions)),
        lesson=lesson,
        material_excerpt=material_excerpt,
    )
    return assessment


@router.post("/{assessment_id}/answer", response_model=AnswerEvaluationResponse)
def submit_quiz_answer(
    assessment_id: int,
    payload: AnswerSubmitRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    assessment = (
        db.query(Assessment)
        .filter(Assessment.id == assessment_id, Assessment.student_id == student.id)
        .first()
    )
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found.")

    question = (
        db.query(QuizQuestion)
        .filter(QuizQuestion.id == payload.question_id, QuizQuestion.assessment_id == assessment.id)
        .first()
    )
    if not question:
        raise HTTPException(status_code=404, detail="Quiz question not found.")

    result = evaluate_student_answer(
        db=db,
        student_id=student.id,
        assessment=assessment,
        question=question,
        student_response=payload.student_response,
        input_method=payload.input_method,
        language=payload.language,
    )
    return result


@router.post("/teach-back", response_model=TeachBackResponse)
def submit_teach_back(
    payload: TeachBackRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return evaluate_teach_back(
        db=db,
        student_id=student.id,
        topic=payload.topic,
        subject=payload.subject,
        language=payload.language or student.preferred_language,
        student_explanation=payload.student_explanation,
        input_method=payload.input_method,
        lesson_id=payload.lesson_id,
    )


@router.post("/language-bridge/start", response_model=LanguageBridgePromptResponse)
def start_language_bridge(
    payload: LanguageBridgeStartRequest,
    student: StudentProfile = Depends(get_current_student),
):
    return build_language_bridge_prompt(payload.topic, payload.source_language or student.preferred_language)


@router.post("/language-bridge/evaluate", response_model=LanguageBridgeEvaluateResponse)
def submit_language_bridge(
    payload: LanguageBridgeEvaluateRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    eval_res = evaluate_language_bridge(
        topic=payload.topic,
        source_language=payload.source_language,
        explanation=payload.student_english_explanation,
    )
    assessment = Assessment(
        student_id=student.id,
        topic=payload.topic,
        subject=payload.subject,
        assessment_type="language_bridge",
        language="en",
        status="completed",
        understanding_score=eval_res["subject_understanding_score"],
        english_fluency_score=eval_res["english_communication_score"],
        feedback_summary=eval_res["subject_feedback"],
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)

    update_concept_mastery(
        db=db,
        student_id=student.id,
        subject=payload.subject,
        topic=payload.topic,
        application_score=eval_res["subject_understanding_score"],
    )
    record_learning_event(
        db,
        student.id,
        "language_bridge",
        payload.subject,
        payload.topic,
        "en",
        {
            "subject_score": eval_res["subject_understanding_score"],
            "english_score": eval_res["english_communication_score"],
        },
    )

    return LanguageBridgeEvaluateResponse(
        assessment_id=assessment.id,
        **eval_res,
    )
