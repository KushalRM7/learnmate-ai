"""Dashboard, Learning Analytics, Personal Revision Coach, and Knowledge Map endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ConceptMastery, StudentProfile
from app.routers.deps import get_current_student
from app.schemas import AnalyticsResponse, DashboardResponse
from app.services.knowledge_map_service import build_student_knowledge_map, find_prerequisite_recommendation
from app.services.learning_analytics_service import get_full_analytics, get_student_dashboard_data
from app.services.revision_service import mark_revision_completed

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    data = get_student_dashboard_data(db, student)
    # Build StudentResponse cleanly
    from app.routers.students import _serialize_student

    data["student"] = _serialize_student(student)
    return data


@router.get("/overview", response_model=AnalyticsResponse)
def get_analytics_overview(
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return get_full_analytics(db, student)


@router.get("/knowledge-map")
def get_knowledge_map(
    topic: str | None = None,
    subject: str = "General",
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    mastery_records = db.query(ConceptMastery).filter(ConceptMastery.student_id == student.id).all()
    kmap = build_student_knowledge_map(mastery_records)
    prereq = find_prerequisite_recommendation(topic, subject) if topic else None
    return {"tracks": kmap["tracks"], "prerequisite_hint": prereq}


@router.post("/revisions/{schedule_id}/complete")
def complete_revision(
    schedule_id: int,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    updated = mark_revision_completed(db, student.id, schedule_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Revision schedule item not found.")
    return {
        "id": updated.id,
        "status": updated.status,
        "interval_days": updated.interval_days,
        "due_at": updated.due_at.isoformat(),
    }
