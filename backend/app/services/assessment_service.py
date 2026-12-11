"""Assessment Intelligence Engine: adaptive quizzes, conceptual grading, and Teach Me Back."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.models import Assessment, Lesson, QuizQuestion, StudentAnswer
from app.services.language_service import LANGUAGE_DISPLAY, get_terms_for_topic, normalize_language
from app.services.learning_analytics_service import record_learning_event, update_concept_mastery
from app.services.llm_provider import llm_provider
from app.services.misconception_service import detect_and_record_misconception
from app.services.revision_service import schedule_revision


def generate_adaptive_quiz(
    db: Session,
    student_id: int,
    topic: str,
    subject: str,
    language: str,
    difficulty: str = "adaptive",
    num_questions: int = 4,
    lesson: Optional[Lesson] = None,
    material_excerpt: str = "",
) -> Assessment:
    """Create a varied adaptive quiz (MCQ, short answer, conceptual, application) grounded in the lesson."""
    lang = normalize_language(language)
    questions_data: Optional[List[Dict[str, Any]]] = None

    if llm_provider.is_live_gemini:
        questions_data = _generate_quiz_with_gemini(
            topic=topic,
            subject=subject,
            lang=lang,
            difficulty=difficulty,
            num_questions=num_questions,
            material_excerpt=material_excerpt,
            lesson_summary=lesson.summary if lesson else "",
        )

    if not questions_data:
        questions_data = _generate_fallback_quiz(
            topic=topic,
            subject=subject,
            lang=lang,
            num_questions=num_questions,
            material_excerpt=material_excerpt,
        )

    assessment = Assessment(
        student_id=student_id,
        lesson_id=lesson.id if lesson else None,
        topic=topic,
        subject=subject,
        assessment_type="quiz",
        language=lang,
        status="in_progress",
    )
    db.add(assessment)
    db.flush()

    for q in questions_data[:num_questions]:
        db.add(
            QuizQuestion(
                assessment_id=assessment.id,
                question_type=q.get("question_type", "mcq"),
                difficulty=q.get("difficulty", "medium"),
                prompt=q["prompt"],
                options=q.get("options", []),
                correct_answer=q["correct_answer"],
                expected_concepts=q.get("expected_concepts", []),
                explanation=q["explanation"],
                grounded_in_material=bool(material_excerpt),
            )
        )

    db.commit()
    db.refresh(assessment)
    return assessment


def _generate_quiz_with_gemini(
    topic: str,
    subject: str,
    lang: str,
    difficulty: str,
    num_questions: int,
    material_excerpt: str,
    lesson_summary: str,
) -> Optional[List[Dict[str, Any]]]:
    lang_name = LANGUAGE_DISPLAY.get(lang, "English")
    context = material_excerpt[:3000] if material_excerpt else lesson_summary
    prompt = f"""
Create {num_questions} educational assessment questions for topic "{topic}" ({subject}) in {lang_name}.
Include a mix of question_type values: "mcq", "conceptual", and "application".
Difficulty target: {difficulty}.
Lesson/Material Context:
{context}

Return JSON:
{{
  "questions": [
    {{
      "question_type": "mcq" | "short_answer" | "conceptual" | "application",
      "difficulty": "easy" | "medium" | "hard",
      "prompt": "Question text",
      "options": ["Option A", "Option B", "Option C", "Option D"] (empty list [] for non-MCQ),
      "correct_answer": "Exact correct option or model conceptual answer",
      "expected_concepts": ["keyword1", "keyword2"],
      "explanation": "Clear explanation of why this is right and common pitfall"
    }}
  ]
}}
"""
    parsed = llm_provider.generate_json(prompt)
    if parsed and isinstance(parsed.get("questions"), list) and parsed["questions"]:
        return parsed["questions"]
    return None


def _generate_fallback_quiz(
    topic: str,
    subject: str,
    lang: str,
    num_questions: int,
    material_excerpt: str,
) -> List[Dict[str, Any]]:
    lowered = topic.lower()
    if any(k in lowered for k in ("newton", "force", "motion")):
        bank = [
            {
                "question_type": "mcq",
                "difficulty": "easy",
                "prompt": "If you apply a net force of 24 N on a 6 kg box on a smooth surface, what is its acceleration?",
                "options": ["2 m/s²", "4 m/s²", "18 m/s²", "144 m/s²"],
                "correct_answer": "4 m/s²",
                "expected_concepts": ["f = ma", "24 / 6", "4"],
                "explanation": "From Newton's Second Law, a = F / m = 24 N / 6 kg = 4 m/s².",
            },
            {
                "question_type": "conceptual",
                "difficulty": "medium",
                "prompt": "Suppose you push two trolleys with the exact same force: Trolley A is empty (5 kg) and Trolley B is loaded (20 kg). Which speeds up faster and why?",
                "options": [],
                "correct_answer": "Trolley A (5 kg) accelerates 4 times faster because acceleration is inversely proportional to mass (a = F/m).",
                "expected_concepts": ["trolley a", "empty", "smaller mass", "inverse", "faster", "less mass"],
                "explanation": "With equal force, smaller mass means less inertia, so acceleration a = F/m is larger.",
            },
            {
                "question_type": "application",
                "difficulty": "medium",
                "prompt": "A cricket ball is already rolling at a steady 5 m/s on a completely frictionless floor. What net horizontal force is needed to keep it moving at 5 m/s?",
                "options": ["0 N (zero net force)", "5 N", "9.8 N", "Depends on its mass"],
                "correct_answer": "0 N (zero net force)",
                "expected_concepts": ["zero", "0 n", "no force", "constant velocity"],
                "explanation": "Net force is needed to CHANGE velocity (accelerate), not to maintain constant velocity when friction is absent.",
            },
            {
                "question_type": "short_answer",
                "difficulty": "hard",
                "prompt": "In your own words, what happens to acceleration if you double both the net force and the mass of an object?",
                "options": [],
                "correct_answer": "Acceleration stays the same, because (2F) / (2m) = F / m.",
                "expected_concepts": ["same", "unchanged", "cancel", "ratio"],
                "explanation": "Since a = F/m, doubling numerator and denominator keeps the ratio unchanged.",
            },
        ]
    elif any(k in lowered for k in ("calculus", "derivative", "limit", "differentiat")):
        bank = [
            {
                "question_type": "mcq",
                "difficulty": "easy",
                "prompt": "What does the derivative f'(x₀) represent geometrically on a graph of y = f(x)?",
                "options": [
                    "The slope of the tangent line at x = x₀",
                    "The total area under the curve",
                    "The y-intercept of the curve",
                    "The average of x and y",
                ],
                "correct_answer": "The slope of the tangent line at x = x₀",
                "expected_concepts": ["slope", "tangent"],
                "explanation": "Geometrically, the derivative at x₀ is the instantaneous slope of the tangent line touching the curve at x₀.",
            },
            {
                "question_type": "mcq",
                "difficulty": "medium",
                "prompt": "If f(x) = x², what is the instantaneous rate of change f'(3) at x = 3?",
                "options": ["3", "6", "9", "2"],
                "correct_answer": "6",
                "expected_concepts": ["6", "2x"],
                "explanation": "The derivative of x² is f'(x) = 2x, so at x = 3, f'(3) = 2(3) = 6.",
            },
            {
                "question_type": "conceptual",
                "difficulty": "medium",
                "prompt": "Why do we need limits (Δx → 0) to define a derivative instead of just dividing Δy / Δx with a large Δx?",
                "options": [],
                "correct_answer": "A large Δx gives only the average slope (secant) between two points; taking Δx → 0 zooms into the exact instantaneous slope at one point.",
                "expected_concepts": ["instantaneous", "secant", "tangent", "average", "zoom", "point"],
                "explanation": "As Δx approaches zero, the secant line pivots into the exact tangent line at a single point.",
            },
            {
                "question_type": "application",
                "difficulty": "medium",
                "prompt": "If a curve reaches a smooth peak (local maximum), what is the value of its derivative at the top?",
                "options": [],
                "correct_answer": "Zero, because the tangent line at the peak is completely flat (horizontal).",
                "expected_concepts": ["zero", "0", "flat", "horizontal"],
                "explanation": "At a smooth peak or valley, the tangent slope stops going up and hasn't started going down, so f'(x) = 0.",
            },
        ]
    elif any(k in lowered for k in ("ohm", "circuit", "voltage", "current", "resistor")):
        bank = [
            {
                "question_type": "mcq",
                "difficulty": "easy",
                "prompt": "A 12 V battery is connected across a 4 Ω resistor. What current flows through the circuit?",
                "options": ["3 A", "48 A", "0.33 A", "8 A"],
                "correct_answer": "3 A",
                "expected_concepts": ["3 a", "12 / 4"],
                "explanation": "By Ohm's Law, I = V / R = 12 V / 4 Ω = 3 A.",
            },
            {
                "question_type": "conceptual",
                "difficulty": "medium",
                "prompt": "If you keep the battery voltage constant and double the resistance, what happens to the electric current?",
                "options": [],
                "correct_answer": "The current is cut in half because current is inversely proportional to resistance (I = V/R).",
                "expected_concepts": ["half", "decreases", "reduces", "inverse"],
                "explanation": "Higher resistance opposes charge flow more strongly, reducing current when voltage stays fixed.",
            },
            {
                "question_type": "application",
                "difficulty": "medium",
                "prompt": "In a simple single-loop circuit (battery → resistor → back to battery), is current smaller after the resistor than before it?",
                "options": ["No, current is the same everywhere in a single loop", "Yes, the resistor uses up current", "Yes, current drops to zero after the resistor", "Only if voltage is high"],
                "correct_answer": "No, current is the same everywhere in a single loop",
                "expected_concepts": ["same", "conserved"],
                "explanation": "Charge is conserved: the same amount of charge per second enters and leaves the resistor; voltage drops, not current.",
            },
        ]
    elif any(k in lowered for k in ("sort", "algorithm", "array", "data structure")):
        bank = [
            {
                "question_type": "mcq",
                "difficulty": "easy",
                "prompt": "What happens during one full pass of Bubble Sort on an unsorted array?",
                "options": [
                    "The largest unsorted element moves to its final position at the end",
                    "The array is split into two halves recursively",
                    "Only the middle element is checked",
                    "Elements are sorted in O(1) time",
                ],
                "correct_answer": "The largest unsorted element moves to its final position at the end",
                "expected_concepts": ["largest", "end", "bubble"],
                "explanation": "Adjacent comparisons push the largest element step by step to the right boundary.",
            },
            {
                "question_type": "conceptual",
                "difficulty": "medium",
                "prompt": "Why does an algorithm like Merge Sort outperform Bubble Sort on 100,000 items?",
                "options": [],
                "correct_answer": "Merge Sort divides the problem in half repeatedly taking O(n log n) steps, whereas Bubble Sort compares pairs across O(n²) steps.",
                "expected_concepts": ["n log n", "divide", "n^2", "fewer comparisons", "faster"],
                "explanation": "At n = 100,000, n² is 10 billion operations while n log₂ n is roughly 1.66 million.",
            },
            {
                "question_type": "application",
                "difficulty": "medium",
                "prompt": "Suppose the array is [1, 2, 3, 4, 5] (already sorted). How can optimized Bubble Sort finish in a single pass?",
                "options": [],
                "correct_answer": "By tracking a 'swapped' flag; if zero swaps happen during the first pass, the algorithm stops early in O(n) time.",
                "expected_concepts": ["swap", "flag", "zero swaps", "early", "already sorted"],
                "explanation": "If no adjacent elements need swapping in an entire pass, the array is guaranteed sorted.",
            },
        ]
    else:
        terms = get_terms_for_topic(topic, lang)
        t0 = terms[0]["english"]
        excerpt_hint = f" (from your uploaded study material: '{material_excerpt[:90].strip()}...')" if material_excerpt else ""
        bank = [
            {
                "question_type": "mcq",
                "difficulty": "easy",
                "prompt": f"Which statement best describes '{t0}' in {topic}{excerpt_hint}?",
                "options": [
                    terms[0]["meaning"],
                    "An unrelated quantity that never affects the system",
                    "A constant value that cannot change under any condition",
                    "Only used for decorative graphs without calculations",
                ],
                "correct_answer": terms[0]["meaning"],
                "expected_concepts": [t0.lower(), "change", "system"],
                "explanation": f"{t0}: {terms[0]['meaning']}",
            },
            {
                "question_type": "conceptual",
                "difficulty": "medium",
                "prompt": f"Explain in 1-2 sentences why {topic} works the way it does when an input variable changes.",
                "options": [],
                "correct_answer": f"In {topic}, changing a primary variable produces a predictable, measurable change in the system's outcome.",
                "expected_concepts": ["change", "cause", "effect", "increase", "decrease", "depends", "relationship"],
                "explanation": "Strong conceptual answers explain the cause-and-effect mechanism rather than just repeating a label.",
            },
            {
                "question_type": "application",
                "difficulty": "medium",
                "prompt": f"Give one real-life or exam example where {topic} applies, and explain what happens.",
                "options": [],
                "correct_answer": f"A real-world situation demonstrating {topic} shows how the governing principle predicts the result.",
                "expected_concepts": ["example", "because", "when", "result", "happen", "use"],
                "explanation": "Connecting theory to a concrete scenario shows genuine transfer of learning.",
            },
        ]

    return bank[:num_questions]


def evaluate_student_answer(
    db: Session,
    student_id: int,
    assessment: Assessment,
    question: QuizQuestion,
    student_response: str,
    input_method: str = "text",
    language: str = "en",
) -> Dict[str, Any]:
    """Evaluate conceptual correctness (not rote wording), detect misconceptions, and update mastery/revision."""
    resp_clean = student_response.strip()
    is_correct = False
    conceptual_score = 0.0
    feedback = ""
    llm_misconception = None
    follow_up_q = None

    if question.question_type == "mcq" and question.options:
        is_correct = resp_clean.lower() == question.correct_answer.strip().lower()
        conceptual_score = 100.0 if is_correct else 20.0
        feedback = (
            f"Spot on! {question.explanation}"
            if is_correct
            else f"Not quite — let's look at why: {question.explanation}"
        )
    else:
        # Try live Gemini conceptual grading first
        graded = None
        if llm_provider.is_live_gemini:
            prompt = f"""
Evaluate this student's answer conceptually (do NOT penalize minor English grammar or spelling errors if the science/math concept is right).
Topic: {assessment.topic} ({assessment.subject})
Question: {question.prompt}
Model Answer: {question.correct_answer}
Expected Concepts: {question.expected_concepts}
Student Response ({input_method}): "{resp_clean}"

Return JSON:
{{
  "is_correct": true/false,
  "conceptual_score": 0 to 100,
  "feedback": "Encouraging, clear explanation of what they got right and what to refine",
  "detected_misconception": null or "concise description of the misconception",
  "follow_up_question": null or "a gentle follow-up question to check if misconception is cleared"
}}
"""
            graded = llm_provider.generate_json(prompt)

        if graded and "conceptual_score" in graded:
            is_correct = bool(graded.get("is_correct", False))
            conceptual_score = float(graded.get("conceptual_score", 50.0))
            feedback = str(graded.get("feedback", question.explanation))
            llm_misconception = graded.get("detected_misconception")
            follow_up_q = graded.get("follow_up_question")
        else:
            # Conceptual keyword + reasoning heuristic fallback
            lowered = resp_clean.lower()
            expected = [k.lower() for k in (question.expected_concepts or [])]
            matched = [k for k in expected if k in lowered]
            ratio = (len(matched) / len(expected)) if expected else (1.0 if len(resp_clean) > 15 else 0.3)
            has_reasoning = any(w in lowered for w in ("because", "so", "when", "since", "therefore", "equals", "means", "faster", "slower", "halves", "doubles"))
            conceptual_score = round(min(100.0, 25.0 + ratio * 60.0 + (15.0 if has_reasoning else 0.0)), 1)
            is_correct = conceptual_score >= 65.0
            if is_correct:
                feedback = f"Great conceptual thinking! You captured the core idea. {question.explanation}"
            else:
                feedback = (
                    f"Good effort — let's strengthen one piece together. {question.explanation}"
                )

    detected_misconception, prereq_msg = detect_and_record_misconception(
        db=db,
        student_id=student_id,
        subject=assessment.subject,
        topic=assessment.topic,
        student_response=resp_clean,
        is_correct=is_correct,
        llm_misconception=llm_misconception,
    )

    if not is_correct and not follow_up_q:
        follow_up_q = (
            f"Quick check to be sure this feels clear: In {assessment.topic}, how would you describe the main cause-and-effect in one simple sentence?"
        )

    answer_row = StudentAnswer(
        assessment_id=assessment.id,
        question_id=question.id,
        student_response=resp_clean,
        input_method=input_method,
        language=language,
        is_correct=is_correct,
        conceptual_score=conceptual_score,
        feedback=feedback,
        detected_misconception=detected_misconception,
        follow_up_question=follow_up_q,
    )
    db.add(answer_row)
    db.flush()

    # Recompute overall assessment score from all answered questions
    all_answers = db.query(StudentAnswer).filter(StudentAnswer.assessment_id == assessment.id).all()
    total_q = db.query(QuizQuestion).filter(QuizQuestion.assessment_id == assessment.id).count()
    avg_score = round(sum(a.conceptual_score for a in all_answers) / len(all_answers), 1) if all_answers else conceptual_score
    assessment.score_percent = avg_score
    if len(all_answers) >= total_q:
        assessment.status = "completed"
        assessment.completed_at = datetime.now(timezone.utc)
        assessment.feedback_summary = (
            f"Completed quiz on {assessment.topic} with {avg_score:.0f}% conceptual accuracy."
        )

    db.commit()

    # Update multi-evidence mastery & spaced repetition schedule
    is_app = question.question_type == "application"
    update_concept_mastery(
        db=db,
        student_id=student_id,
        subject=assessment.subject,
        topic=assessment.topic,
        quiz_accuracy=avg_score,
        application_score=conceptual_score if is_app else None,
    )
    schedule_revision(db, student_id, assessment.subject, assessment.topic, avg_score)
    record_learning_event(
        db,
        student_id,
        "quiz_answered",
        assessment.subject,
        assessment.topic,
        language,
        {"conceptual_score": conceptual_score, "is_correct": is_correct},
    )

    return {
        "question_id": question.id,
        "is_correct": is_correct,
        "conceptual_score": conceptual_score,
        "correct_answer": question.correct_answer,
        "feedback": feedback,
        "explanation": question.explanation,
        "detected_misconception": detected_misconception,
        "follow_up_question": follow_up_q,
        "recommended_prerequisite": prereq_msg,
        "assessment_score_percent": assessment.score_percent,
    }


def evaluate_teach_back(
    db: Session,
    student_id: int,
    topic: str,
    subject: str,
    language: str,
    student_explanation: str,
    input_method: str = "text",
    lesson_id: Optional[int] = None,
) -> Dict[str, Any]:
    """Evaluate 'Teach Me Back': grades conceptual understanding separately from English fluency."""
    lang = normalize_language(language)
    terms = get_terms_for_topic(topic, lang)
    expected_labels = [t["english"].split("(")[0].strip() for t in terms]

    parsed = None
    if llm_provider.is_live_gemini:
        prompt = f"""
A student is doing a "Teach Me Back" exercise on "{topic}" ({subject}) in language "{lang}".
IMPORTANT RULE: Evaluate SUBJECT UNDERSTANDING completely separately from English fluency! Broken grammar or mixed Kannada/Hindi/Telugu-English words must NEVER lower the subject understanding score if the scientific/mathematical idea is right.

Student's explanation:
"{student_explanation}"

Return JSON:
{{
  "understanding_score": 0-100,
  "english_fluency_score": 0-100 (or null if regional language),
  "concepts_covered": ["concept1", ...],
  "missing_concepts": ["concept2", ...],
  "logical_flow_feedback": "...",
  "application_feedback": "...",
  "supportive_feedback": "Warm encouraging feedback",
  "improvement_tips": ["tip1", "tip2"]
}}
"""
        parsed = llm_provider.generate_json(prompt)

    is_fallback = parsed is None
    if not parsed:
        lowered = student_explanation.lower()
        words = [w for w in lowered.split() if w.strip()]
        covered = []
        missing = []
        for t in terms:
            head = t["english"].split("(")[0].strip()
            keys = [w.lower() for w in head.split() if len(w) > 2]
            if any(k in lowered for k in keys) or t["regional"].split("(")[0].strip().lower() in lowered:
                covered.append(head)
            else:
                missing.append(head)

        has_logic = any(w in lowered for w in ("because", "so", "when", "if", "means", "therefore", "causes", "andre", "kyunki", "endukante"))
        has_example = any(w in lowered for w in ("example", "like", "imagine", "suppose", "for instance", "box", "car", "ball", "bike"))

        understanding_score = round(
            min(
                100.0,
                35.0
                + (len(covered) / max(1, len(terms))) * 35.0
                + (15.0 if has_logic else 5.0)
                + (15.0 if has_example else 0.0),
            ),
            1,
        )
        fluency_score = round(min(100.0, 45.0 + min(30.0, len(words) * 1.2) + (20.0 if "." in student_explanation else 8.0)), 1) if lang == "en" else None

        parsed = {
            "understanding_score": understanding_score,
            "english_fluency_score": fluency_score,
            "concepts_covered": covered or [f"Core intuition of {topic}"],
            "missing_concepts": missing,
            "logical_flow_feedback": (
                "Your explanation connects cause and effect clearly!"
                if has_logic
                else "Try using connecting words like 'because' or 'when' so each step flows naturally into the next."
            ),
            "application_feedback": (
                "Awesome job grounding your explanation with a concrete example!"
                if has_example
                else "Adding one quick everyday example (like pushing a cart or climbing a hill) makes your explanation even stronger."
            ),
            "supportive_feedback": (
                f"Wonderful effort teaching {topic} in your own words! "
                + (
                    "You explained the core ideas clearly."
                    if understanding_score >= 70
                    else "You're building the right intuition — let's fill in one or two missing pieces together."
                )
            ),
            "improvement_tips": [
                f"Mention how {missing[0]} plays a role." if missing else "Try explaining one edge case or numerical check.",
                "Remember: clear thinking matters far more than textbook wording!",
            ],
        }

    assessment = Assessment(
        student_id=student_id,
        lesson_id=lesson_id,
        topic=topic,
        subject=subject,
        assessment_type="teach_back",
        language=lang,
        status="completed",
        understanding_score=float(parsed["understanding_score"]),
        english_fluency_score=parsed.get("english_fluency_score"),
        feedback_summary=parsed["supportive_feedback"],
        completed_at=datetime.now(timezone.utc),
    )
    db.add(assessment)
    db.flush()

    db.add(
        StudentAnswer(
            assessment_id=assessment.id,
            question_id=None,
            student_response=student_explanation,
            input_method=input_method,
            language=lang,
            is_correct=float(parsed["understanding_score"]) >= 65.0,
            conceptual_score=float(parsed["understanding_score"]),
            english_fluency_score=parsed.get("english_fluency_score"),
            feedback=parsed["supportive_feedback"],
        )
    )
    db.commit()
    db.refresh(assessment)

    update_concept_mastery(
        db=db,
        student_id=student_id,
        subject=subject,
        topic=topic,
        teach_back_score=float(parsed["understanding_score"]),
    )
    schedule_revision(db, student_id, subject, topic, float(parsed["understanding_score"]))
    record_learning_event(
        db,
        student_id,
        "teach_back",
        subject,
        topic,
        lang,
        {"understanding_score": parsed["understanding_score"]},
    )

    return {
        "assessment_id": assessment.id,
        "topic": topic,
        "understanding_score": float(parsed["understanding_score"]),
        "english_fluency_score": parsed.get("english_fluency_score"),
        "concepts_covered": parsed.get("concepts_covered", expected_labels[:1]),
        "missing_concepts": parsed.get("missing_concepts", []),
        "logical_flow_feedback": parsed["logical_flow_feedback"],
        "application_feedback": parsed["application_feedback"],
        "supportive_feedback": parsed["supportive_feedback"],
        "improvement_tips": parsed.get("improvement_tips", []),
        "provider_used": llm_provider.provider_name if not is_fallback else "development_fallback",
        "is_fallback_ai": is_fallback,
    }
