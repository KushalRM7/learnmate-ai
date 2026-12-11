"""Teaching Intelligence Engine: source-grounded, multilingual, multi-mode empathetic teaching."""

from typing import Any, Dict, List, Optional
from app.services.llm_provider import llm_provider
from app.services.language_service import (
    LANGUAGE_DISPLAY,
    detect_language_from_text,
    get_terms_for_topic,
    normalize_language,
)
from app.services.visual_service import select_visual_for_topic


EXPLANATION_MODES: Dict[str, Dict[str, str]] = {
    "simple": {
        "label": "Simple Explanation",
        "description": "Beginner-friendly everyday words with zero intimidation.",
    },
    "detailed": {
        "label": "Detailed Step-by-Step",
        "description": "Careful step-by-step teaching from basics to full picture.",
    },
    "real_world": {
        "label": "Real-World Examples",
        "description": "Everyday Indian & real-life analogies you can picture immediately.",
    },
    "technical": {
        "label": "Technical & Academic",
        "description": "Formal definitions, scientific laws, and precise terminology.",
    },
    "exam_prep": {
        "label": "Exam Preparation",
        "description": "Structured key points, definitions, and scoring tips for exams.",
    },
    "mathematical": {
        "label": "Mathematical & Derivations",
        "description": "Equations, step-by-step derivations, and worked numerical examples.",
    },
}


# Curated multilingual knowledge seeds for offline development fallback (used ONLY when Gemini API key is absent)
MULTILINGUAL_TOPIC_SEEDS: Dict[str, Dict[str, Dict[str, str]]] = {
    "newton": {
        "en": {
            "intro": "Newton's Second Law explains how much an object speeds up (accelerates) when you push or pull it.",
            "analogy": "Imagine pushing an empty shopping trolley vs. a trolley full of rice sacks. With the same push, the lighter trolley speeds up much faster!",
            "math": "F = m × a, where F is Net Force (Newtons, N), m is Mass (kg), and a is Acceleration (m/s²). Example: A 20 N force on a 4 kg box gives a = 20 / 4 = 5 m/s².",
            "exam": "Statement: The rate of change of momentum of a body is directly proportional to the applied unbalanced force and takes place in the direction of the force (F = ma, SI unit: Newton).",
        },
        "kn": {
            "intro": "ನ್ಯೂಟನ್‌ನ ಎರಡನೇ ನಿಯಮವು (Newton's Second Law) ಒಂದು ವಸ್ತುವಿನ ಮೇಲೆ ಬಲ (Force) ಹಾಕಿದಾಗ ಅದು ಎಷ್ಟು ವೇಗವಾಗಿ ಚಲಿಸುತ್ತದೆ ಎಂಬುದನ್ನು ವಿವರಿಸುತ್ತದೆ.",
            "analogy": "ಉದಾಹರಣೆಗೆ: ಖಾಲಿ ಸೈಕಲ್ ತಳ್ಳುವುದು ಸುಲಭ, ಆದರೆ ಭಾರವಾದ ಬ್ಯಾಗ್ ಇರುವ ಸೈಕಲ್ ತಳ್ಳಲು ಹೆಚ್ಚು ಬಲ ಬೇಕು. ಒಂದೇ ಬಲ ಹಾಕಿದರೆ ಕಡಿಮೆ ದ್ರವ್ಯರಾಶಿಯ ವಸ್ತು ಬೇಗ ವೇಗ ಪಡೆಯುತ್ತದೆ!",
            "math": "ಸೂತ್ರ: F = m × a. ಇಲ್ಲಿ F = ಬಲ (Newton), m = ದ್ರವ್ಯರಾಶಿ (kg), a = ತ್ವರಣ (m/s²). ಉದಾಹರಣೆ: 4 kg ವಸ್ತುವಿಗೆ 20 N ಬಲ ಹಾಕಿದರೆ, a = 20 / 4 = 5 m/s².",
            "exam": "ಪರೀಕ್ಷಾ ಉತ್ತರ: ಒಂದು ವಸ್ತುವಿನ ಆವೇಗದ ಬದಲಾವಣೆಯ ದರವು ಅದರ ಮೇಲೆ ಪ್ರಯೋಗಿಸಿದ ನಿವ್ವಳ ಬಲಕ್ಕೆ ನೇರ ಅನುಪಾತದಲ್ಲಿರುತ್ತದೆ (F = ma, SI ಏಕಮಾನ: ನ್ಯೂಟನ್).",
        },
        "hi": {
            "intro": "न्यूटन का दूसरा नियम (Newton's Second Law) बताता है कि जब किसी वस्तु पर बल (Force) लगाया जाता है, तो उसमें कितना त्वरण (Acceleration) उत्पन्न होता है।",
            "analogy": "उदाहरण: एक खाली ठेले को धक्का देना आसान है, लेकिन अनाज से भरे भारी ठेले को उतनी ही तेजी से चलाने के लिए ज्यादा बल चाहिए।",
            "math": "सूत्र: F = m × a, जहाँ F = कुल बल (N), m = द्रव्यमान (kg), और a = त्वरण (m/s²)। उदाहरण: 4 kg के डिब्बे पर 20 N बल लगाने से a = 20 / 4 = 5 m/s² होगा।",
            "exam": "परीक्षा बिंदु: किसी वस्तु के संवेग में परिवर्तन की दर उस पर लगने वाले असंतुलित बल के समानुपाती होती है (F = ma, SI मात्रक: न्यूटन)।",
        },
        "te": {
            "intro": "న్యూటన్ రెండవ నియమం (Newton's Second Law) ఒక వస్తువుపై బలం (Force) ప్రయోగించినప్పుడు దానిలో కలిగే త్వరణాన్ని (Acceleration) వివరిస్తుంది.",
            "analogy": "ఉదాహరణ: ఖాళీ ట్రాలీని నెట్టడం సులభం, కానీ బరువైన సంచులతో నిండిన ట్రాలీని అదే వేగంతో కదిలించడానికి ఎక్కువ బలం కావాలి.",
            "math": "సూత్రం: F = m × a. ఇక్కడ F = బలం (N), m = ద్రవ్యరాశి (kg), a = త్వరణం (m/s²). ఉదాహరణ: 4 kg వస్తువుపై 20 N బలం పెడితే, a = 20 / 4 = 5 m/s².",
            "exam": "పరీక్షా నిర్వచనం: ఒక వస్తువు యొక్క ద్రవ్యవేగ మార్పు రేటు దానిపై పనిచేసే నికర బాహ్య బలానికి అనులోమానుపాతంలో ఉంటుంది (F = ma).",
        },
    },
    "calculus": {
        "en": {
            "intro": "A derivative measures the exact speed of change at one single instant — like the speedometer reading in a car at an exact second.",
            "analogy": "Think of climbing a hill: average speed is total height divided by total time, while the derivative is how steep the path is right under your shoes at this moment.",
            "math": "f'(x) = lim(h→0) [f(x+h) - f(x)] / h. For f(x) = x², f'(x) = 2x. At x = 3, the tangent slope is 2(3) = 6.",
            "exam": "Key Rules: d/dx(xⁿ) = n·xⁿ⁻¹, d/dx(sin x) = cos x, and the derivative represents the slope of the tangent to y = f(x).",
        },
        "kn": {
            "intro": "ವ್ಯುತ್ಪನ್ನ (Derivative) ಎಂದರೆ ಒಂದು ಕ್ಷಣದಲ್ಲಿ ಆಗುವ ನಿಖರವಾದ ಬದಲಾವಣೆಯ ದರ — ಬೈಕ್‌ನ ಸ್ಪೀಡೋಮೀಟರ್ ಆ ಕ್ಷಣದ ವೇಗ ತೋರಿಸುವಂತೆ!",
            "analogy": "ಬೆಟ್ಟ ಹತ್ತುವಾಗ ಪ್ರತಿ ಹೆಜ್ಜೆಯಲ್ಲೂ ಇಳಿಜಾರು ಬದಲಾಗುತ್ತದೆ. ಆ ಒಂದು ಬಿಂದುವಿನ ಇಳಿಜಾರೇ (Tangent slope) ಆ ಬಿಂದುವಿನ derivative ಆಗಿರುತ್ತದೆ.",
            "math": "ಸೂತ್ರ: f'(x) = lim(h→0) [f(x+h) - f(x)] / h. ಉದಾಹರಣೆ: f(x) = x² ಆದರೆ f'(x) = 2x. x = 3 వద్ద ಇಳಿಜಾರು = 6.",
            "exam": "ಪರೀಕ್ಷಾ ಸೂತ್ರಗಳು: d/dx(xⁿ) = n·xⁿ⁻¹, ಮತ್ತು ಒಂದು ವಕ್ರರೇಖೆಯ ಸ್ಪರ್ಶರೇಖೆಯ ಇಳಿಜಾರು dy/dx ಆಗಿರುತ್ತದೆ.",
        },
        "hi": {
            "intro": "अवकलज (Derivative) किसी एक ठीक क्षण में होने वाले परिवर्तन की दर को मापता है — जैसे कार का स्पीडोमीटर किसी पल की रफ्तार बताता है।",
            "analogy": "पहाड़ी पर चढ़ते समय हर बिंदु पर ढलान अलग होती है; किसी एक बिंदु की ठीक ढलान ही उस बिंदु का derivative है।",
            "math": "सूत्र: f'(x) = lim(h→0) [f(x+h) - f(x)] / h। यदि f(x) = x², तो f'(x) = 2x और x = 3 पर ढलान = 6 होगी।",
            "exam": "परीक्षा सूत्र: d/dx(xⁿ) = n·xⁿ⁻¹, तथा वक्र y = f(x) पर स्पर्श रेखा की ढाल dy/dx होती है।",
        },
        "te": {
            "intro": "ఉత్పన్నం (Derivative) అంటే ఒక ఖచ్చితమైన క్షణంలో జరిగే మార్పు రేటు — బైక్ స్పీడోమీటర్ ఆ క్షణంలో వేగాన్ని చూపినట్లు!",
            "analogy": "కొండ ఎక్కుతున్నప్పుడు ప్రతి అడుగు దగ్గర వాలు మారుతుంది. ఒక బిందువు వద్ద ఉన్న ఖచ్చితమైన వాలే ఆ బిందువు derivative.",
            "math": "సూత్రం: f'(x) = lim(h→0) [f(x+h) - f(x)] / h. f(x) = x² అయితే f'(x) = 2x. x = 3 వద్ద వాలు = 6.",
            "exam": "పరీక్షా ముఖ్యాంశాలు: d/dx(xⁿ) = n·xⁿ⁻¹ మరియు వక్రరేఖపై స్పర్శరేఖ వాలు dy/dx.",
        },
    },
}


def generate_structured_lesson(
    topic: str,
    subject: str,
    language: str,
    explanation_mode: str,
    student_level: str = "School",
    material_excerpt: str = "",
    material_title: str = "",
) -> Dict[str, Any]:
    """Generate a structured, visual-synchronized, source-grounded lesson."""
    lang = normalize_language(language)
    mode = explanation_mode if explanation_mode in EXPLANATION_MODES else "simple"
    visual = select_visual_for_topic(topic, subject)
    terms = get_terms_for_topic(topic, lang)

    has_material = bool(material_excerpt and len(material_excerpt.strip()) > 30)
    grounding_status = "uploaded_material" if has_material else "general"

    # Attempt live Gemini generation when API key is configured
    if llm_provider.is_live_gemini:
        ai_result = _generate_lesson_with_gemini(
            topic=topic,
            subject=subject,
            lang=lang,
            mode=mode,
            student_level=student_level,
            material_excerpt=material_excerpt,
            material_title=material_title,
            visual=visual,
        )
        if ai_result:
            ai_result["visual_key"] = visual["visual_key"]
            ai_result["visual"] = visual
            ai_result["grounding_status"] = "hybrid" if has_material else "general"
            ai_result["provider_used"] = llm_provider.provider_name
            ai_result["is_fallback_ai"] = False
            if not ai_result.get("vocabulary_bridge"):
                ai_result["vocabulary_bridge"] = terms
            return ai_result

    # Honest, structured offline/development fallback
    return _generate_fallback_lesson(
        topic=topic,
        subject=subject,
        lang=lang,
        mode=mode,
        student_level=student_level,
        material_excerpt=material_excerpt,
        material_title=material_title,
        visual=visual,
        terms=terms,
        grounding_status=grounding_status,
    )


def _generate_lesson_with_gemini(
    topic: str,
    subject: str,
    lang: str,
    mode: str,
    student_level: str,
    material_excerpt: str,
    material_title: str,
    visual: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    lang_name = LANGUAGE_DISPLAY.get(lang, "English")
    mode_desc = EXPLANATION_MODES[mode]["description"]
    step_list = [f"Step {s['step_index']}: {s['label']} ({s['highlight']})" for s in visual.get("steps", [])]

    system_instruction = (
        "You are LEARNMATE AI, an empathetic, fear-free personal academic tutor for students in India. "
        "Never shame a student. Teach step-by-step instead of just summarizing. "
        "Clearly distinguish content extracted from uploaded study material vs. your additional helpful explanation. "
        "Respond ONLY with valid JSON matching the requested schema."
    )

    material_block = (
        f"\nUPLOADED STUDY MATERIAL ('{material_title}'):\n\"\"\"\n{material_excerpt[:4500]}\n\"\"\"\n"
        "Ground your lesson in this material first, and mark sections derived directly from it with source_attribution='uploaded_material'. "
        "Additional analogies or clarifications must use source_attribution='ai_explanation'."
        if material_excerpt
        else "\nNo uploaded material was attached; generate a clear, accurate academic lesson using source_attribution='ai_explanation'."
    )

    prompt = f"""
Teach the topic "{topic}" (Subject: {subject}, Student Level: {student_level}).
Target Language: {lang_name} (if regional language like Kannada/Hindi/Telugu, write naturally in that language while keeping universal technical symbols/equations clear; mixed academic terms in parentheses are helpful).
Explanation Mode: {mode} — {mode_desc}.
Visual Synchronization Steps available on the right screen: {step_list}
{material_block}

Return JSON with exact keys:
{{
  "title": "Lesson title in target language / clear academic title",
  "summary": "2-sentence encouraging overview in target language",
  "sections": [
    {{
      "heading": "Section heading",
      "content": "Clear teaching explanation tailored to the chosen mode and target language (3-5 sentences).",
      "source_attribution": "uploaded_material" or "ai_explanation",
      "key_terms": ["term1", "term2"],
      "visual_step_index": 0,
      "visual_highlight": "matching highlight id"
    }}
  ],
  "check_understanding_prompt": "A warm question asking if the student understood and inviting any doubt."
}}
Create 3 to 4 sections aligned with the visual steps.
"""
    parsed = llm_provider.generate_json(prompt=prompt, system_instruction=system_instruction)
    if not parsed or not isinstance(parsed.get("sections"), list) or not parsed["sections"]:
        return None

    sections: List[Dict[str, Any]] = []
    steps = visual.get("steps", [])
    for idx, sec in enumerate(parsed["sections"][:5]):
        step_idx = int(sec.get("visual_step_index", min(idx, max(0, len(steps) - 1)))) if steps else 0
        highlight = sec.get("visual_highlight") or (steps[step_idx]["highlight"] if step_idx < len(steps) else None)
        sections.append(
            {
                "order_index": idx,
                "heading": str(sec.get("heading", f"Part {idx + 1}")),
                "content": str(sec.get("content", "")),
                "source_attribution": (
                    "uploaded_material"
                    if sec.get("source_attribution") == "uploaded_material" and material_excerpt
                    else "ai_explanation"
                ),
                "key_terms": [str(t) for t in sec.get("key_terms", [])[:6]],
                "visual_step_index": step_idx,
                "visual_highlight": highlight,
            }
        )

    return {
        "title": str(parsed.get("title", topic)),
        "summary": str(parsed.get("summary", "")),
        "sections": sections,
        "check_understanding_prompt": str(
            parsed.get(
                "check_understanding_prompt",
                "Did this explanation make sense so far? Ask any doubt freely — we can try another example anytime!",
            )
        ),
    }


def _generate_fallback_lesson(
    topic: str,
    subject: str,
    lang: str,
    mode: str,
    student_level: str,
    material_excerpt: str,
    material_title: str,
    visual: Dict[str, Any],
    terms: List[Dict[str, str]],
    grounding_status: str,
) -> Dict[str, Any]:
    lowered = topic.lower()
    seed_key = "newton" if any(k in lowered for k in ("newton", "force", "motion")) else (
        "calculus" if any(k in lowered for k in ("calculus", "derivative", "limit", "differentiat")) else None
    )
    seed = MULTILINGUAL_TOPIC_SEEDS.get(seed_key, {}).get(lang) if seed_key else None
    steps = visual.get("steps", [])

    greetings = {
        "en": f"Let's understand {topic} together at your own pace ({student_level} level).",
        "kn": f"ಬನ್ನಿ, {topic} ವಿಷಯವನ್ನು ಭಯವಿಲ್ಲದೆ ಸುಲಭವಾಗಿ ಒಟ್ಟಿಗೆ ಅರ್ಥಮಾಡಿಕೊಳ್ಳೋಣ.",
        "hi": f"आइए बिना किसी झिझक के {topic} को आसान तरीके से साथ मिलकर समझते हैं।",
        "te": f"రండి, భయం లేకుండా {topic} విషయాన్ని సులభంగా కలిసి అರ್ಥం చేసుకుందాం.",
    }
    checks = {
        "en": "Did this step make sense to you? Tell me which part felt tricky, or ask any question in your own words!",
        "kn": "ಇಲ್ಲಿಯವರೆಗೆ ಅರ್ಥವಾಯಿತೇ? ಯಾವ ಭಾಗ ಕಷ್ಟವೆನಿಸಿತು ಎಂದು ಧೈರ್ಯವಾಗಿ ಕೇಳಿ — ಬೇಕಾದರೆ ಇನ್ನೊಂದು ಉದಾಹರಣೆಯೊಂದಿಗೆ ನೋಡೋಣ!",
        "hi": "क्या यहाँ तक समझ आया? कोई भी संदेह हो तो बेझिझक पूछें — हम इसे एक और आसान उदाहरण से देख सकते हैं!",
        "te": "ఇక్కడి వరకు అర్థమైందా? ఏదైనా సందేహం ఉంటే నిర్భయంగా అడగండి — మరో సులభమైన ఉదాహరణతో చూద్దాం!",
    }

    sections: List[Dict[str, Any]] = []

    if material_excerpt:
        excerpt_clean = " ".join(material_excerpt.strip().split())[:650]
        sections.append(
            {
                "order_index": len(sections),
                "heading": f"From Your Uploaded Material ({material_title or 'Study Document'})",
                "content": (
                    f"Based directly on your uploaded notes:\n\"{excerpt_clean}\"\n\n"
                    "Let's unpack this core material step by step so nothing feels rushed."
                ),
                "source_attribution": "uploaded_material",
                "key_terms": [t["english"] for t in terms[:3]],
                "visual_step_index": 0,
                "visual_highlight": steps[0]["highlight"] if steps else None,
            }
        )

    # Core concept section tailored by mode & language
    if seed:
        core_text = seed["intro"]
        analogy_text = seed["analogy"]
        math_text = seed["math"]
        exam_text = seed["exam"]
    else:
        core_text = (
            f"{topic} ({subject}) describes a fundamental relationship between key quantities in this topic. "
            f"Instead of memorizing words, focus on what changes, what stays constant, and why the outcome happens."
        )
        analogy_text = (
            f"Real-world connection: Think of {topic} like an everyday cause-and-effect system — when you adjust the input "
            "you can directly observe the response in the interactive visual panel on the right."
        )
        math_text = (
            f"Mathematical / structural view: Identify the governing variables of {topic}, write down the relationship clearly, "
            "check the units or edge cases, and plug in simple test numbers to verify your intuition."
        )
        exam_text = (
            f"Exam structure for {topic}: (1) Clear 2-line definition, (2) Formula or principle with symbol meanings, "
            "(3) Labeled diagram/graph, and (4) One crisp worked example or application."
        )

    if mode == "simple":
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Core Idea in Simple Words",
                "content": core_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["regional"] for t in terms[:2]],
                "visual_step_index": min(1, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(1, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Everyday Example You Can Picture",
                "content": analogy_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms[:2]],
                "visual_step_index": min(2, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(2, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
    elif mode == "real_world":
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Everyday Life Analogy",
                "content": analogy_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["regional"] for t in terms[:3]],
                "visual_step_index": 0,
                "visual_highlight": steps[0]["highlight"] if steps else None,
            }
        )
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Connecting Analogy Back to Theory",
                "content": f"{core_text}\n\nNotice how the right-side visual demonstrates this exact behavior when you change values.",
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms[:3]],
                "visual_step_index": min(1, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(1, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
    elif mode == "mathematical":
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Equations, Symbols & Worked Example",
                "content": math_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms[:3]],
                "visual_step_index": min(1, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(1, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Intuition Behind the Formula",
                "content": core_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["regional"] for t in terms[:2]],
                "visual_step_index": min(2, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(2, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
    elif mode == "exam_prep":
        sections.append(
            {
                "order_index": len(sections),
                "heading": "High-Scoring Exam Answer Blueprint",
                "content": exam_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms[:3]],
                "visual_step_index": 0,
                "visual_highlight": steps[0]["highlight"] if steps else None,
            }
        )
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Formula & Common Pitfalls to Avoid",
                "content": math_text,
                "source_attribution": "ai_explanation",
                "key_terms": ["Units", "Sign Convention", "Definition"],
                "visual_step_index": min(1, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(1, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
    elif mode == "technical":
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Formal Academic Definition",
                "content": f"{exam_text}\n\n{core_text}",
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms],
                "visual_step_index": 0,
                "visual_highlight": steps[0]["highlight"] if steps else None,
            }
        )
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Formal Quantitative Formulation",
                "content": math_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms[:3]],
                "visual_step_index": min(1, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(1, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
    else:  # detailed
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Step 1: Foundational Concept",
                "content": core_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["regional"] for t in terms[:2]],
                "visual_step_index": 0,
                "visual_highlight": steps[0]["highlight"] if steps else None,
            }
        )
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Step 2: Real-World Mechanism",
                "content": analogy_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms[:2]],
                "visual_step_index": min(1, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(1, len(steps) - 1)]["highlight"] if steps else None,
            }
        )
        sections.append(
            {
                "order_index": len(sections),
                "heading": "Step 3: Mathematical Precision",
                "content": math_text,
                "source_attribution": "ai_explanation",
                "key_terms": [t["english"] for t in terms[1:3]] or [topic],
                "visual_step_index": min(2, len(steps) - 1) if steps else 0,
                "visual_highlight": steps[min(2, len(steps) - 1)]["highlight"] if steps else None,
            }
        )

    return {
        "title": f"{topic} — {EXPLANATION_MODES[mode]['label']}",
        "summary": greetings.get(lang, greetings["en"]),
        "sections": sections,
        "grounding_status": "hybrid" if material_excerpt else grounding_status,
        "provider_used": "development_fallback",
        "is_fallback_ai": True,
        "visual_key": visual["visual_key"],
        "visual": visual,
        "vocabulary_bridge": terms,
        "check_understanding_prompt": checks.get(lang, checks["en"]),
    }


def answer_follow_up_question(
    question: str,
    topic: str,
    subject: str,
    preferred_language: str,
    explanation_mode: str,
    material_excerpt: str = "",
    recent_history: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Respond empathetically to unlimited follow-up doubts, supporting language switching and mixed-language queries."""
    detected_lang = detect_language_from_text(question, preferred_language)
    visual = select_visual_for_topic(topic, subject)

    if llm_provider.is_live_gemini:
        lang_name = LANGUAGE_DISPLAY.get(detected_lang, "English")
        history_txt = "\n".join(f"{h['role'].upper()}: {h['message']}" for h in (recent_history or [])[-6:])
        mat_txt = f"\nUploaded Study Material Context:\n{material_excerpt[:3000]}\n" if material_excerpt else ""
        prompt = f"""
You are LEARNMATE AI ("Learn Without Fear"). A student studying "{topic}" ({subject}) asked:
"{question}"

Reply warmly and encouragingly in {lang_name} using explanation style "{explanation_mode}".
- Never shame the student, even if they say "I still don't understand" or repeat the question.
- If they seem confused, immediately offer a simpler real-world analogy or smaller step.
- Explicitly mention if an answer comes from their uploaded material vs. general explanation.
{mat_txt}
Recent Conversation:
{history_txt}
"""
        text = llm_provider.generate_text(prompt)
        if text:
            return {
                "reply": text,
                "detected_language": detected_lang,
                "source_attribution": "uploaded_material" if material_excerpt else "ai_explanation",
                "visual": visual,
                "provider_used": llm_provider.provider_name,
                "is_fallback_ai": False,
            }

    # Empathetic offline fallback
    lowered = question.lower()
    confused = any(p in lowered for p in ("don't understand", "dont understand", "confused", "hard", "again", "didn't get", "ಅರ್ಥ", "समझ", "అర్థం"))
    terms = get_terms_for_topic(topic, detected_lang)
    seed_key = "newton" if any(k in topic.lower() for k in ("newton", "force", "motion")) else (
        "calculus" if any(k in topic.lower() for k in ("calculus", "derivative", "limit")) else None
    )
    seed = MULTILINGUAL_TOPIC_SEEDS.get(seed_key, {}).get(detected_lang) if seed_key else None

    if detected_lang == "kn":
        prefix = "ಯಾವುದೇ ತೊಂದರೆ ಇಲ್ಲ! " if confused else "ಒಳ್ಳೆಯ ಪ್ರಶ್ನೆ! "
        core = seed["analogy"] if (confused and seed) else (seed["intro"] if seed else f"{topic} ವಿಷಯವನ್ನು ಹಂತ ಹಂತವಾಗಿ ನೋಡೋಣ.")
        mat_note = "\n\n(ನಿಮ್ಮ ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ನೋಟ್ಸ್ ಆಧಾರಿತ: " + material_excerpt[:180].replace("\n", " ") + "...)" if material_excerpt else ""
        reply = f"{prefix}{core}{mat_note}\n\nಬಲಭಾಗದ ಚಿತ್ರವನ್ನು ನೋಡುತ್ತಾ ಇನ್ನಷ್ಟು ಪ್ರಶ್ನೆ ಇದ್ದರೆ ಕೇಳಿ!"
    elif detected_lang == "hi":
        prefix = "कोई बात नहीं! चलिए इसे एक सरल उदाहरण से समझते हैं। " if confused else "बहुत अच्छा सवाल! "
        core = seed["analogy"] if (confused and seed) else (seed["intro"] if seed else f"आइए {topic} को आसान भाषा में समझें।")
        mat_note = "\n\n(आपके अपलोड किए गए नोट्स से: " + material_excerpt[:180].replace("\n", " ") + "...)" if material_excerpt else ""
        reply = f"{prefix}{core}{mat_note}\n\nअगर अभी भी कोई डाउट हो, तो बिना झिझक दोबारा पूछें!"
    elif detected_lang == "te":
        prefix = "పర్వాలేదు! దీన్ని ఒక సులభమైన ఉదాహరణతో అర్థం చేసుకుందాం. " if confused else "మంచి ప్రశ్న! "
        core = seed["analogy"] if (confused and seed) else (seed["intro"] if seed else f"{topic} ను మనం చిన్న చిన్న దశలుగా చూద్దాం.")
        mat_note = "\n\n(మీరు అప్‌లోడ్ చేసిన మెటీరియల్ నుండి: " + material_excerpt[:180].replace("\n", " ") + "...)" if material_excerpt else ""
        reply = f"{prefix}{core}{mat_note}\n\nఇంకా ఏమైనా సందేహం ఉంటే నిర్భయంగా అడగండి!"
    else:
        prefix = "No problem at all! Let's try a simpler everyday angle. " if confused else "Great question! "
        core = seed["analogy"] if (confused and seed) else (
            seed["math"] if "formula" in lowered or "math" in lowered or "calculate" in lowered else (
                seed["intro"] if seed else f"In {topic}, focus on the core relationship: {terms[0]['english']} connects directly to {terms[0]['meaning']}"
            )
        )
        mat_note = (
            f"\n\nGrounded in your uploaded material: \"{material_excerpt[:220].replace(chr(10), ' ')}...\""
            if material_excerpt
            else ""
        )
        reply = f"{prefix}{core}{mat_note}\n\nWould you like to test this with a quick interactive step on the right panel or try another example?"

    return {
        "reply": reply,
        "detected_language": detected_lang,
        "source_attribution": "uploaded_material" if material_excerpt else "ai_explanation",
        "visual": visual,
        "provider_used": "development_fallback",
        "is_fallback_ai": True,
    }
