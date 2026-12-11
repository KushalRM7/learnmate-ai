"""Student onboarding, profile management, and settings endpoints."""

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import StudentProfile, User
from app.routers.deps import get_current_student
from app.schemas import StudentCreateRequest, StudentResponse, StudentUpdateRequest
from app.services.language_service import normalize_language

router = APIRouter(prefix="/api/students", tags=["students"])


def _serialize_student(profile: StudentProfile) -> StudentResponse:
    return StudentResponse(
        id=profile.id,
        external_token=profile.user.external_token,
        name=profile.name,
        academic_level=profile.academic_level,
        educational_stream=profile.educational_stream,
        subject_interests=profile.subject_interests or [],
        preferred_language=profile.preferred_language,
        explanation_style=profile.explanation_style,
        voice_enabled=profile.voice_enabled,
        voice_speed=profile.voice_speed,
        learning_preferences=profile.learning_preferences or {},
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


@router.post("/onboard", response_model=StudentResponse)
def onboard_student(payload: StudentCreateRequest, db: Session = Depends(get_db)):
    token = uuid.uuid4().hex
    user = User(external_token=token, display_name=payload.name.strip())
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        name=payload.name.strip(),
        academic_level=payload.academic_level,
        educational_stream=payload.educational_stream,
        subject_interests=payload.subject_interests,
        preferred_language=normalize_language(payload.preferred_language),
        explanation_style=payload.explanation_style,
        voice_enabled=payload.voice_enabled,
        voice_speed=payload.voice_speed,
        learning_preferences=payload.learning_preferences,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return _serialize_student(profile)


@router.get("/me", response_model=StudentResponse)
def get_my_profile(student: StudentProfile = Depends(get_current_student)):
    return _serialize_student(student)


@router.patch("/me", response_model=StudentResponse)
def update_my_profile(
    payload: StudentUpdateRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    if payload.name is not None:
        student.name = payload.name.strip()
        student.user.display_name = student.name
    if payload.academic_level is not None:
        student.academic_level = payload.academic_level
    if payload.educational_stream is not None:
        student.educational_stream = payload.educational_stream
    if payload.subject_interests is not None:
        student.subject_interests = payload.subject_interests
    if payload.preferred_language is not None:
        student.preferred_language = normalize_language(payload.preferred_language)
    if payload.explanation_style is not None:
        student.explanation_style = payload.explanation_style
    if payload.voice_enabled is not None:
        student.voice_enabled = payload.voice_enabled
    if payload.voice_speed is not None:
        student.voice_speed = max(0.6, min(1.5, payload.voice_speed))
    if payload.learning_preferences is not None:
        student.learning_preferences = payload.learning_preferences

    db.commit()
    db.refresh(student)
    return _serialize_student(student)
