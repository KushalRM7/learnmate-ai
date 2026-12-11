"""Personal Revision Coach: spaced-repetition scheduling when students struggle or finish topics."""

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models import RevisionSchedule


def schedule_revision(
    db: Session,
    student_id: int,
    subject: str,
    topic: str,
    performance_score: float,
    reason: str = "",
) -> RevisionSchedule:
    """Create or update a spaced-repetition revision schedule using SM-2 style intervals."""
    now = datetime.now(timezone.utc)
    existing = (
        db.query(RevisionSchedule)
        .filter(
            RevisionSchedule.student_id == student_id,
            RevisionSchedule.topic == topic,
        )
        .first()
    )

    if performance_score < 60.0:
        interval_days = 1
        recommended_approach = "real_world"
        status = "due"
        due_at = now  # ready to revise immediately or within 24h
        msg = reason or f"You found {topic} a bit tricky earlier ({performance_score:.0f}%). Let's revise it using a different real-world example!"
    elif performance_score < 80.0:
        prev_interval = existing.interval_days if existing else 1
        interval_days = min(7, max(2, prev_interval * 2))
        recommended_approach = "mathematical"
        status = "upcoming"
        due_at = now + timedelta(days=interval_days)
        msg = reason or f"Good progress on {topic} ({performance_score:.0f}%). A quick check-in in {interval_days} days will lock it in."
    else:
        prev_interval = existing.interval_days if existing else 2
        interval_days = min(21, max(5, prev_interval * 2))
        recommended_approach = "exam_prep"
        status = "upcoming"
        due_at = now + timedelta(days=interval_days)
        msg = reason or f"Strong understanding of {topic} ({performance_score:.0f}%)! Scheduled light spaced review in {interval_days} days."

    if existing:
        existing.interval_days = interval_days
        existing.due_at = due_at
        existing.status = status
        existing.reason = msg
        existing.recommended_approach = recommended_approach
        db.commit()
        db.refresh(existing)
        return existing

    schedule = RevisionSchedule(
        student_id=student_id,
        subject=subject,
        topic=topic,
        reason=msg,
        recommended_approach=recommended_approach,
        interval_days=interval_days,
        due_at=due_at,
        status=status,
    )
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


def mark_revision_completed(db: Session, student_id: int, schedule_id: int) -> RevisionSchedule | None:
    sched = (
        db.query(RevisionSchedule)
        .filter(RevisionSchedule.id == schedule_id, RevisionSchedule.student_id == student_id)
        .first()
    )
    if not sched:
        return None
    sched.completed_count += 1
    sched.interval_days = min(30, max(3, sched.interval_days * 2))
    sched.due_at = datetime.now(timezone.utc) + timedelta(days=sched.interval_days)
    sched.status = "completed"
    db.commit()
    db.refresh(sched)
    return sched
