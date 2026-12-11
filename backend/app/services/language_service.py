"""Multilingual language registry, code-mixed detection, and Language Bridge support."""

from typing import Dict, List

SUPPORTED_LANGUAGES: Dict[str, Dict[str, str]] = {
    "en": {
        "code": "en",
        "name": "English",
        "native_name": "English",
        "speech_locale": "en-IN",
        "script": "Latin",
        "status": "active",
    },
    "kn": {
        "code": "kn",
        "name": "Kannada",
        "native_name": "ಕನ್ನಡ",
        "speech_locale": "kn-IN",
        "script": "Kannada",
        "status": "active",
    },
    "hi": {
        "code": "hi",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "speech_locale": "hi-IN",
        "script": "Devanagari",
        "status": "active",
    },
    "te": {
        "code": "te",
        "name": "Telugu",
        "native_name": "తెలుగు",
        "speech_locale": "te-IN",
        "script": "Telugu",
        "status": "active",
    },
}

EXTENSIBLE_LANGUAGES: List[Dict[str, str]] = [
    {"code": "ta", "name": "Tamil", "native_name": "தமிழ்", "speech_locale": "ta-IN", "status": "architecture_ready"},
    {"code": "ml", "name": "Malayalam", "native_name": "മലയാളം", "speech_locale": "ml-IN", "status": "architecture_ready"},
    {"code": "mr", "name": "Marathi", "native_name": "मराठी", "speech_locale": "mr-IN", "status": "architecture_ready"},
    {"code": "bn", "name": "Bengali", "native_name": "বাংলা", "speech_locale": "bn-IN", "status": "architecture_ready"},
]

LANGUAGE_DISPLAY = {
    "en": "English",
    "kn": "Kannada (ಕನ್ನಡ)",
    "hi": "Hindi (हिन्दी)",
    "te": "Telugu (తెలుగు)",
}

# Bilingual term banks for the Language Bridge & local multilingual teaching fallback
TOPIC_TERM_BANKS: Dict[str, List[Dict[str, str]]] = {
    "newton": [
        {
            "english": "Force (F)",
            "kn": "ಬಲ (Force)",
            "hi": "बल (Force)",
            "te": "బలం (Force)",
            "meaning": "A push or pull that can change the motion or shape of an object.",
        },
        {
            "english": "Mass (m)",
            "kn": "ದ್ರವ್ಯರಾಶಿ (Mass)",
            "hi": "द्रव्यमान (Mass)",
            "te": "ద్రవ్యరాశి (Mass)",
            "meaning": "The amount of matter in an object, measuring its resistance to acceleration (inertia).",
        },
        {
            "english": "Acceleration (a)",
            "kn": "ತ್ವರಣ (Acceleration)",
            "hi": "त्वरण (Acceleration)",
            "te": "త్వరణం (Acceleration)",
            "meaning": "The rate at which velocity changes over time (m/s²).",
        },
        {
            "english": "Net External Force",
            "kn": "ಒಟ್ಟು ಬಾಹ್ಯ ಬಲ (Net Force)",
            "hi": "कुल बाहरी बल (Net Force)",
            "te": "నికర బాహ్య బలం (Net Force)",
            "meaning": "The vector sum of all forces acting on an object.",
        },
    ],
    "calculus": [
        {
            "english": "Derivative (dy/dx)",
            "kn": "ವ್ಯುತ್ಪನ್ನ / ಬದಲಾವಣೆಯ ದರ (Derivative)",
            "hi": "अवकलज / परिवर्तन की दर (Derivative)",
            "te": "ఉత్పన్నం / మార్పు రేటు (Derivative)",
            "meaning": "The instantaneous rate of change of a function with respect to a variable.",
        },
        {
            "english": "Limit",
            "kn": "ಸೀಮೆ (Limit)",
            "hi": "सीमा (Limit)",
            "te": "అవధి (Limit)",
            "meaning": "The value a function approaches as the input approaches a given point.",
        },
        {
            "english": "Tangent Slope",
            "kn": "ಸ್ಪರ್ಶರೇಖೆಯ ಇಳಿಜಾರು (Tangent Slope)",
            "hi": "स्पर्श रेखा की ढलान (Tangent Slope)",
            "te": "స్పర్శరేఖ వాలు (Tangent Slope)",
            "meaning": "The steepness of a curve at a single exact point.",
        },
    ],
    "sorting": [
        {
            "english": "Time Complexity",
            "kn": "ಸಮಯ ಸಂಕೀರ್ಣತೆ (Time Complexity)",
            "hi": "समय जटिलता (Time Complexity)",
            "te": "సమయ సంక్లిష్టత (Time Complexity)",
            "meaning": "How the number of steps grows as the input size n increases.",
        },
        {
            "english": "Comparison & Swap",
            "kn": "ಹೋಲಿಕೆ ಮತ್ತು ಅದಲುಬದಲು (Compare & Swap)",
            "hi": "तुलना और अदला-बदली (Compare & Swap)",
            "te": "పోలిక మరియు మార్పిడి (Compare & Swap)",
            "meaning": "Checking two elements and exchanging their positions to restore order.",
        },
        {
            "english": "Partition / Pivot",
            "kn": "ವಿಭಾಗ / ಪಿವೋಟ್ (Pivot)",
            "hi": "विभाजन / पिवट (Pivot)",
            "te": "విభజన / పివోట్ (Pivot)",
            "meaning": "Choosing a reference element to split smaller items left and larger items right.",
        },
    ],
    "molecule": [
        {
            "english": "Covalent Bond",
            "kn": "ಸಹಸಂಯೋಜಕ ಬಂಧ (Covalent Bond)",
            "hi": "सहसंयोजक बंध (Covalent Bond)",
            "te": "సమయోజనీయ బంధం (Covalent Bond)",
            "meaning": "A chemical bond formed when atoms share one or more pairs of electrons.",
        },
        {
            "english": "Valence Electrons",
            "kn": "ಸಂಯೋಜಕ ಎಲೆಕ್ಟ್ರಾನ್‌ಗಳು (Valence Electrons)",
            "hi": "संयोजी इलेक्ट्रॉन (Valence Electrons)",
            "te": "సంయోజక ఎలక్ట్రాన్లు (Valence Electrons)",
            "meaning": "Electrons in the outermost shell that participate in chemical bonding.",
        },
    ],
    "circuit": [
        {
            "english": "Potential Difference (Voltage, V)",
            "kn": "ವಿಭವಾಂತರ (Voltage)",
            "hi": "विभवांतर (Voltage)",
            "te": "పొటెన్షియల్ తేడా (Voltage)",
            "meaning": "Electrical energy difference per unit charge pushing current through a circuit.",
        },
        {
            "english": "Electric Current (I)",
            "kn": "ವಿದ್ಯುತ್ ಪ್ರವಾಹ (Current)",
            "hi": "विद्युत धारा (Current)",
            "te": "విద్యుత్ ప్రవాహం (Current)",
            "meaning": "Rate of flow of electric charge through a conductor (Amperes).",
        },
        {
            "english": "Resistance (R)",
            "kn": "ರೋಧ (Resistance)",
            "hi": "प्रतिरोध (Resistance)",
            "te": "నిరోధం (Resistance)",
            "meaning": "Opposition offered by a material to the flow of electric current (Ohms).",
        },
    ],
}

DEFAULT_TERMS: List[Dict[str, str]] = [
    {
        "english": "Core Principle",
        "kn": "ಮೂಲ ತತ್ವ (Core Principle)",
        "hi": "मूल सिद्धांत (Core Principle)",
        "te": "ప్రాథమిక సూత్రం (Core Principle)",
        "meaning": "The foundational rule explaining why the phenomenon behaves consistently.",
    },
    {
        "english": "Cause and Effect",
        "kn": "ಕಾರಣ ಮತ್ತು ಪರಿಣಾಮ (Cause and Effect)",
        "hi": "कारण और प्रभाव (Cause and Effect)",
        "te": "కారణం మరియు ఫలితం (Cause and Effect)",
        "meaning": "How changing one variable directly leads to a measurable change in another.",
    },
    {
        "english": "Real-World Application",
        "kn": "ದೈನಂದಿನ ಅನ್ವಯ (Application)",
        "hi": "व्यावहारिक उपयोग (Application)",
        "te": "నిజ జీవిత వినియోగం (Application)",
        "meaning": "How the concept is observed or used in everyday technology and nature.",
    },
]


def normalize_language(lang: str | None) -> str:
    if not lang:
        return "en"
    cleaned = lang.strip().lower()
    aliases = {
        "english": "en",
        "en-in": "en",
        "kannada": "kn",
        "kn-in": "kn",
        "kanglish": "kn",
        "hindi": "hi",
        "hi-in": "hi",
        "hinglish": "hi",
        "telugu": "te",
        "te-in": "te",
        "tenglish": "te",
    }
    code = aliases.get(cleaned, cleaned)
    return code if code in SUPPORTED_LANGUAGES else "en"


def detect_language_from_text(text: str, default_lang: str = "en") -> str:
    """Detect Kannada, Hindi, Telugu scripts or explicit mixed-language requests."""
    if not text:
        return normalize_language(default_lang)

    # Check Unicode blocks first
    for ch in text:
        cp = ord(ch)
        if 0x0C80 <= cp <= 0x0CFF:
            return "kn"
        if 0x0900 <= cp <= 0x097F:
            return "hi"
        if 0x0C00 <= cp <= 0x0C7F:
            return "te"

    lowered = text.lower()
    if any(word in lowered for word in ("in kannada", "kannada", "ಕನ್ನಡ", "heli", "artha", "beku", "andre", "yaake")):
        return "kn"
    if any(word in lowered for word in ("in hindi", "hindi", "हिन्दी", "samjhao", "kaise", "kyun", "kya hai")):
        return "hi"
    if any(word in lowered for word in ("in telugu", "telugu", "తెలుగు", "cheppu", "ela", "enduku", "enti")):
        return "te"
    if "in english" in lowered:
        return "en"

    return normalize_language(default_lang)


def get_terms_for_topic(topic: str, source_language: str = "kn") -> List[Dict[str, str]]:
    lowered = topic.lower()
    matched = DEFAULT_TERMS
    if any(k in lowered for k in ("newton", "force", "motion", "inertia", "momentum")):
        matched = TOPIC_TERM_BANKS["newton"]
    elif any(k in lowered for k in ("calculus", "derivative", "limit", "differentiat", "integral", "function", "quadratic", "graph")):
        matched = TOPIC_TERM_BANKS["calculus"]
    elif any(k in lowered for k in ("sort", "algorithm", "array", "tree", "graph", "data structure", "binary", "stack", "queue")):
        matched = TOPIC_TERM_BANKS["sorting"]
    elif any(k in lowered for k in ("molecule", "atom", "bond", "chemistry", "water", "reaction", "periodic")):
        matched = TOPIC_TERM_BANKS["molecule"]
    elif any(k in lowered for k in ("ohm", "circuit", "current", "voltage", "resistor", "electric")):
        matched = TOPIC_TERM_BANKS["circuit"]

    lang = normalize_language(source_language)
    return [
        {
            "english": item["english"],
            "regional": item.get(lang, item["kn"]),
            "meaning": item["meaning"],
        }
        for item in matched
    ]


def build_language_bridge_prompt(topic: str, source_language: str) -> Dict:
    lang = normalize_language(source_language)
    lang_label = SUPPORTED_LANGUAGES.get(lang, SUPPORTED_LANGUAGES["en"])["name"]
    terms = get_terms_for_topic(topic, lang)
    sentence_frames = [
        f"In {topic}, the main idea is that ___ causes ___.",
        "When we increase ___, we observe that ___ changes proportionally/inversely.",
        "A practical example of this concept is ___, because ___.",
        "Therefore, mathematically or conceptually, we can state that ___.",
    ]
    return {
        "topic": topic,
        "source_language": lang,
        "intro_message": (
            f"You explored {topic} in {lang_label}! Now let's build your Language Bridge "
            "so you can explain the exact same concept confidently in clear academic English."
        ),
        "key_terms": terms,
        "sentence_frames": sentence_frames,
        "practice_prompt": (
            f"Try explaining '{topic}' in 2-4 sentences of academic English using at least two of the key terms above. "
            "Don't worry about perfect grammar — focus on expressing the idea clearly!"
        ),
    }


def evaluate_language_bridge(topic: str, source_language: str, explanation: str) -> Dict:
    terms = get_terms_for_topic(topic, source_language)
    lowered = explanation.lower()
    words = [w.strip(".,!?;:()") for w in lowered.split() if w.strip()]
    word_count = len(words)

    terms_used = []
    suggested = []
    for t in terms:
        eng_head = t["english"].split("(")[0].strip().lower()
        keywords = [k for k in eng_head.split() if len(k) > 2]
        if any(k in lowered for k in keywords):
            terms_used.append(t["english"])
        else:
            suggested.append(t["english"])

    # Separate conceptual clarity from English communication polish
    has_reasoning = any(conn in lowered for conn in ("because", "when", "if", "so", "therefore", "causes", "means", "equal", "rate", "change"))
    subject_score = min(100.0, 45.0 + len(terms_used) * 20.0 + (20.0 if has_reasoning else 0.0) + min(15.0, word_count * 0.8))

    # English communication checks sentence structure & academic phrasing separately
    has_punctuation = any(p in explanation for p in (".", ","))
    sentence_count = max(1, explanation.count(".") + explanation.count("!") + explanation.count("?"))
    english_score = min(
        100.0,
        40.0
        + (15.0 if word_count >= 12 else word_count * 1.1)
        + (15.0 if has_reasoning else 5.0)
        + (15.0 if has_punctuation else 5.0)
        + min(15.0, len(terms_used) * 7.5),
    )

    if terms_used:
        subject_feedback = f"Great conceptual understanding! You connected {topic} accurately using {', '.join(terms_used)}."
    else:
        subject_feedback = (
            f"You shared your understanding of {topic}. Try anchoring your explanation with specific academic terms like "
            f"{', '.join(suggested[:2])} to make the scientific meaning even sharper."
        )

    if english_score >= 75:
        english_feedback = (
            f"Clear academic English across {sentence_count} sentence(s). Your cause-and-effect phrasing is easy to follow."
        )
    else:
        english_feedback = (
            "Good start! Your idea comes across, and you can make the English sound more academic by connecting steps with "
            "'because', 'when', or 'therefore', and ending each thought as a complete sentence."
        )

    top_terms = [t["english"].split("(")[0].strip() for t in terms[:2]]
    polished = (
        f"In {topic}, {top_terms[0] if top_terms else 'the core quantity'} directly governs how the system behaves"
        + (f" through {top_terms[1]}." if len(top_terms) > 1 else ".")
        + " For example, when the input changes, the resulting output responds in a predictable, measurable way."
    )

    return {
        "subject_understanding_score": round(subject_score, 1),
        "english_communication_score": round(english_score, 1),
        "subject_feedback": subject_feedback,
        "english_feedback": english_feedback,
        "polished_academic_example": polished,
        "terms_used_well": terms_used,
        "suggested_terms": suggested[:3],
    }
