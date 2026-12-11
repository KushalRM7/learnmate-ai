"""Shared router dependencies enforcing per-student data isolation."""

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import StudentProfile, User


def get_current_student(
    x_student_token: str | None = Header(default=None, alias="X-Student-Token"),
    db: Session = Depends(get_db),
) -> StudentProfile:
    if not x_student_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Student-Token header. Complete onboarding or select your profile first.",
        )
    user = db.query(User).filter(User.external_token == x_student_token).first()
    if not user or not user.profile:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Student profile not found for the provided token.",
        )
    return user.profile
