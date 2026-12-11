"""Learning Intelligence Engine: authentic multi-evidence mastery estimation & non-shaming analytics."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import (
    Assessment,
    ConceptMastery,
    LearningHistory,
    Lesson,
    Misconception,
    RevisionSchedule,
    UploadedMaterial,
)
from app.services.knowledge_map_service import build_student_knowledge_map


def record_learning_event(
    db: Session,
    student_id: int,
    event_type: str,
    subject: str,
    topic: str,
    language: str = "en",
    details: Optional[Dict[str, Any]] = None,
) -> None:
    db.add(
        LearningHistory(
            student_id=student_id,
            event_type=event_type,
            subject=subject,
            topic=topic,
            language=language,
            details=details or {},
        )
    )
    db.commit()


def update_concept_mastery(
    db: Session,
    student_id: int,
    subject: str,
    topic: str,
    lesson_viewed: bool = False,
    quiz_accuracy: Optional[float] = None,
    teach_back_score: Optional[float] = None,
    application_score: Optional[float] = None,
) -> ConceptMastery:
    """Estimate mastery from multiple pieces of evidence (lesson engagement, quiz, teach-back, application)."""
    rec = (
        db.query(ConceptMastery)
        .filter(ConceptMastery.student_id == student_id, ConceptMastery.topic == topic)
        .first()
    )
    if not rec:
        rec = ConceptMastery(
            student_id=student_id,
            subject=subject,
            topic=topic,
            mastery_score=20.0 if lesson_viewed else 0.0,
            lesson_views=1 if lesson_viewed else 0,
        )
        db.add(rec)
    else:
        if lesson_viewed:
            rec.lesson_views += 1

    if quiz_accuracy is not None:
        rec.quiz_accuracy = round(
            quiz_accuracy if rec.quiz_accuracy is None else (rec.quiz_accuracy * 0.4 + quiz_accuracy * 0.6), 1
        )
    if teach_back_score is not None:
        rec.teach_back_score = round(
            teach_back_score if rec.teach_back_score is None else (rec.teach_back_score * 0.35 + teach_back_score * 0.65),
            1,
        )
    if application_score is not None:
        rec.application_score = round(
            application_score if rec.application_score is None else (rec.application_score * 0.4 + application_score * 0.6),
            1,
        )

    # Multi-evidence weighted mastery estimate (never quiz score alone)
    evidence_parts = []
    weights = []
    engagement_component = min(100.0, 25.0 + rec.lesson_views * 15.0)
    evidence_parts.append(engagement_component)
    weights.append(0.15)

    if rec.quiz_accuracy is not None:
        evidence_parts.append(rec.quiz_accuracy)
        weights.append(0.30)
    if rec.teach_back_score is not None:
        evidence_parts.append(rec.teach_back_score)
        weights.append(0.35)
    if rec.application_score is not None:
        evidence_parts.append(rec.application_score)
        weights.append(0.20)

    total_w = sum(weights)
    score = sum(p * w for p, w in zip(evidence_parts, weights)) / total_w if total_w > 0 else 20.0
    rec.mastery_score = round(min(100.0, max(0.0, score)), 1)
    rec.last_practiced_at = datetime.now(timezone.utc)

    if rec.mastery_score >= 80:
        rec.confidence_level = "strong"
    elif rec.mastery_score >= 60:
        rec.confidence_level = "steady"
    elif rec.mastery_score >= 35:
        rec.confidence_level = "building"
    else:
        rec.confidence_level = "exploring"

    db.commit()
    db.refresh(rec)
    return rec


def get_student_dashboard_data(db: Session, student: Any) -> Dict[str, Any]:
    lessons = (
        db.query(Lesson)
        .filter(Lesson.student_id == student.id)
        .order_by(Lesson.updated_at.desc())
        .all()
    )
    materials_count = db.query(UploadedMaterial).filter(UploadedMaterial.student_id == student.id).count()
    mastery_records = (
        db.query(ConceptMastery)
        .filter(ConceptMastery.student_id == student.id)
        .order_by(ConceptMastery.updated_at.desc())
        .all()
    )
    revisions = (
        db.query(RevisionSchedule)
        .filter(RevisionSchedule.student_id == student.id)
        .order_by(RevisionSchedule.due_at.asc())
        .all()
    )
    misconceptions = (
        db.query(Misconception)
        .filter(Misconception.student_id == student.id, Misconception.resolved == False)  # noqa: E712
        .order_by(Misconception.occurrence_count.desc())
        .all()
    )

    avg_mastery = round(sum(m.mastery_score for m in mastery_records) / len(mastery_records), 1) if mastery_records else 0.0
    strong_topics = [
        {"topic": m.topic, "subject": m.subject, "mastery_score": m.mastery_score, "confidence_level": m.confidence_level}
        for m in mastery_records
        if m.mastery_score >= 70
    ]
    weak_topics = [
        {"topic": m.topic, "subject": m.subject, "mastery_score": m.mastery_score, "confidence_level": m.confidence_level}
        for m in mastery_records
        if m.mastery_score < 70
    ]

    # Recommended next topics from knowledge map
    kmap = build_student_knowledge_map(mastery_records)
    recommended_next: List[Dict[str, Any]] = []
    for track in kmap["tracks"]:
        for node in track["nodes"]:
            if node["status"] == "not_started":
                recommended_next.append(
                    {"topic": node["label"], "subject": track["subject"], "level": node["level"]}
                )
                if len(recommended_next) >= 4:
                    break
        if len(recommended_next) >= 4:
            break

    return {
        "student": student,
        "total_topics_studied": len({l.topic for l in lessons} | {m.topic for m in mastery_records}),
        "completed_lessons": sum(1 for l in lessons if l.is_completed),
        "total_materials": materials_count,
        "average_mastery": avg_mastery,
        "recent_lessons": [
            {
                "id": l.id,
                "title": l.title,
                "topic": l.topic,
                "subject": l.subject,
                "language": l.language,
                "explanation_mode": l.explanation_mode,
                "updated_at": l.updated_at.isoformat(),
            }
            for l in lessons[:6]
        ],
        "weak_topics": weak_topics[:5],
        "strong_topics": strong_topics[:5],
        "due_revisions": [
            {
                "id": r.id,
                "topic": r.topic,
                "subject": r.subject,
                "reason": r.reason,
                "recommended_approach": r.recommended_approach,
                "status": r.status,
                "due_at": r.due_at.isoformat(),
            }
            for r in revisions[:5]
        ],
        "active_misconceptions": [
            {
                "id": mc.id,
                "topic": mc.topic,
                "subject": mc.subject,
                "description": mc.description,
                "correction_hint": mc.correction_hint,
                "occurrence_count": mc.occurrence_count,
            }
            for mc in misconceptions[:5]
        ],
        "recommended_next_topics": recommended_next,
    }


def get_full_analytics(db: Session, student: Any) -> Dict[str, Any]:
    mastery_records = (
        db.query(ConceptMastery)
        .filter(ConceptMastery.student_id == student.id)
        .order_by(ConceptMastery.mastery_score.desc())
        .all()
    )
    lessons = db.query(Lesson).filter(Lesson.student_id == student.id).all()
    assessments = (
        db.query(Assessment)
        .filter(Assessment.student_id == student.id)
        .order_by(Assessment.created_at.desc())
        .all()
    )
    misconceptions = (
        db.query(Misconception)
        .filter(Misconception.student_id == student.id)
        .order_by(Misconception.occurrence_count.desc())
        .all()
    )
    history = (
        db.query(LearningHistory)
        .filter(LearningHistory.student_id == student.id)
        .order_by(LearningHistory.created_at.desc())
        .limit(25)
        .all()
    )
    revisions = (
        db.query(RevisionSchedule)
        .filter(RevisionSchedule.student_id == student.id)
        .order_by(RevisionSchedule.due_at.asc())
        .all()
    )

    quiz_scores = [a.score_percent for a in assessments if a.assessment_type == "quiz" and a.score_percent is not None]
    teach_backs = [a for a in assessments if a.assessment_type == "teach_back"]

    overview = {
        "total_topics_studied": len({l.topic for l in lessons} | {m.topic for m in mastery_records}),
        "total_lessons": len(lessons),
        "completed_lessons": sum(1 for l in lessons if l.is_completed),
        "quizzes_taken": len(quiz_scores),
        "average_quiz_score": round(sum(quiz_scores) / len(quiz_scores), 1) if quiz_scores else None,
        "teach_backs_completed": len(teach_backs),
        "average_mastery": round(sum(m.mastery_score for m in mastery_records) / len(mastery_records), 1)
        if mastery_records
        else 0.0,
    }

    mastery_list = [
        {
            "topic": m.topic,
            "subject": m.subject,
            "mastery_score": m.mastery_score,
            "lesson_views": m.lesson_views,
            "quiz_accuracy": m.quiz_accuracy,
            "teach_back_score": m.teach_back_score,
            "application_score": m.application_score,
            "confidence_level": m.confidence_level,
            "last_practiced_at": m.last_practiced_at.isoformat(),
        }
        for m in mastery_records
    ]

    progress_over_time = [
        {
            "date": a.created_at.strftime("%b %d %H:%M"),
            "topic": a.topic,
            "type": a.assessment_type,
            "score": round(a.understanding_score if a.understanding_score is not None else (a.score_percent or 0.0), 1),
        }
        for a in reversed(assessments[:15])
        if (a.score_percent is not None or a.understanding_score is not None)
    ]

    return {
        "overview": overview,
        "concept_mastery": mastery_list,
        "strong_topics": [m for m in mastery_list if m["mastery_score"] >= 70],
        "topics_needing_revision": [m for m in mastery_list if m["mastery_score"] < 70],
        "repeated_misconceptions": [
            {
                "id": mc.id,
                "topic": mc.topic,
                "subject": mc.subject,
                "description": mc.description,
                "correction_hint": mc.correction_hint,
                "occurrence_count": mc.occurrence_count,
                "resolved": mc.resolved,
            }
            for mc in misconceptions
        ],
        "teach_back_results": [
            {
                "id": tb.id,
                "topic": tb.topic,
                "subject": tb.subject,
                "understanding_score": tb.understanding_score,
                "english_fluency_score": tb.english_fluency_score,
                "feedback_summary": tb.feedback_summary,
                "created_at": tb.created_at.isoformat(),
            }
            for tb in teach_backs[:10]
        ],
        "learning_history": [
            {
                "id": h.id,
                "event_type": h.event_type,
                "subject": h.subject,
                "topic": h.topic,
                "language": h.language,
                "details": h.details,
                "created_at": h.created_at.isoformat(),
            }
            for h in history
        ],
        "revision_reminders": [
            {
                "id": r.id,
                "topic": r.topic,
                "subject": r.subject,
                "reason": r.reason,
                "recommended_approach": r.recommended_approach,
                "interval_days": r.interval_days,
                "status": r.status,
                "due_at": r.due_at.isoformat(),
            }
            for r in revisions
        ],
        "progress_over_time": progress_over_time,
    }
