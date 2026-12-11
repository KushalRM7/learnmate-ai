"""Misconception Detection Engine: identifies common conceptual errors and links prerequisite help."""

from typing import Optional, Tuple
from sqlalchemy.orm import Session
from app.models import Misconception
from app.services.knowledge_map_service import find_prerequisite_recommendation


MISCONCEPTION_PATTERNS = [
    (
        ("newton", "force", "motion"),
        ("constant velocity", "needs force to keep moving", "heavier falls faster", "force equals velocity", "m/a"),
        "Confusing force with velocity or thinking continuous motion always requires a continuous net force.",
        "Remember: Net force causes acceleration (change in velocity), not steady velocity. With zero net force, an already moving object keeps moving smoothly!",
    ),
    (
        ("ohm", "circuit", "current", "voltage"),
        ("voltage is used up", "current gets used up", "resistance increases current"),
        "Thinking electric current gets 'consumed' by a resistor or that higher resistance increases current.",
        "Current stays the same through a single series loop; voltage drops across the resistor, and higher resistance reduces current (I = V/R).",
    ),
    (
        ("derivative", "calculus", "differentiat"),
        ("average", "value of function", "y/x", "slope is y"),
        "Confusing the derivative (instantaneous rate of change) with the function's height f(x) or average slope y/x.",
        "The derivative f'(x) is the tangent slope at one exact point, not the y-value itself.",
    ),
    (
        ("sort", "algorithm"),
        ("o(1)", "o(n) worst", "never swaps"),
        "Underestimating comparison-sorting complexity or mixing up best-case vs. worst-case passes.",
        "Comparison sorts like Bubble or Insertion Sort take O(n²) in the worst case because elements may need multiple comparisons across passes.",
    ),
]


def detect_and_record_misconception(
    db: Session,
    student_id: int,
    subject: str,
    topic: str,
    student_response: str,
    is_correct: bool,
    llm_misconception: Optional[str] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Detect conceptual misunderstandings, persist/increment in DB, and suggest prerequisite revision."""
    if is_correct and not llm_misconception:
        return None, None

    detected_desc = llm_misconception
    correction_hint = "Let's review the core mechanism with a quick visual example."
    lowered_topic = topic.lower()
    lowered_resp = student_response.lower()

    if not detected_desc:
        for topic_keys, error_phrases, desc, hint in MISCONCEPTION_PATTERNS:
            if any(k in lowered_topic for k in topic_keys) and any(p in lowered_resp for p in error_phrases):
                detected_desc = desc
                correction_hint = hint
                break

    if not detected_desc and not is_correct:
        detected_desc = f"Incomplete or inverted relationship when explaining {topic}."
        correction_hint = f"Check how the key variables in {topic} depend on each other, then try one simple numerical case."

    if detected_desc:
        existing = (
            db.query(Misconception)
            .filter(
                Misconception.student_id == student_id,
                Misconception.topic == topic,
                Misconception.description == detected_desc,
                Misconception.resolved == False,  # noqa: E712
            )
            .first()
        )
        if existing:
            existing.occurrence_count += 1
        else:
            db.add(
                Misconception(
                    student_id=student_id,
                    subject=subject,
                    topic=topic,
                    description=detected_desc,
                    correction_hint=correction_hint,
                    occurrence_count=1,
                )
            )
        db.commit()

    prereq = find_prerequisite_recommendation(topic, subject)
    prereq_msg = prereq["message"] if prereq else None
    return detected_desc, prereq_msg
