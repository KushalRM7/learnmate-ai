"""Speech & Voice-First Provider Abstraction.

Clearly distinguishes browser Web Speech API support from server-side Indian speech providers
such as Bhashini without falsely claiming capabilities that have not been verified.
"""

from typing import Any, Dict, List
from app.config import settings


LANGUAGE_SPEECH_CONFIG: List[Dict[str, Any]] = [
    {
        "code": "en",
        "name": "English (India)",
        "bcp47": "en-IN",
        "browser_stt_note": "Supported in Chromium/Edge Web Speech API; accuracy varies with microphone & background noise.",
        "browser_tts_note": "Uses installed system voices for en-IN / en-GB / en-US.",
        "mixed_language_support": "Accepts English and code-mixed phonetic queries when typed or confirmed via transcript review.",
    },
    {
        "code": "kn",
        "name": "Kannada (ಕನ್ನಡ)",
        "bcp47": "kn-IN",
        "browser_stt_note": "Browser Web Speech API supports kn-IN in Chrome/Edge when online; confirm transcript before sending.",
        "browser_tts_note": "Uses installed OS Kannada TTS voice if present; falls back to readable text when voice pack is missing.",
        "mixed_language_support": "Supports Kannada-English (Kanglish) text input and bilingual transcript confirmation.",
    },
    {
        "code": "hi",
        "name": "Hindi (हिन्दी)",
        "bcp47": "hi-IN",
        "browser_stt_note": "Supported via hi-IN in Chromium Web Speech API when online.",
        "browser_tts_note": "Uses installed OS Hindi TTS voice if available.",
        "mixed_language_support": "Supports Hinglish and Devanagari queries.",
    },
    {
        "code": "te",
        "name": "Telugu (తెలుగు)",
        "bcp47": "te-IN",
        "browser_stt_note": "Supported via te-IN in Chromium Web Speech API when online.",
        "browser_tts_note": "Uses installed OS Telugu TTS voice if available.",
        "mixed_language_support": "Supports Tenglish and Telugu script queries.",
    },
]


def get_speech_capabilities() -> Dict[str, Any]:
    bhashini_configured = bool(settings.bhashini_api_key and settings.bhashini_user_id)
    active_provider = "bhashini" if (settings.speech_provider == "bhashini" and bhashini_configured) else "web_speech_browser_with_text_fallback"
    return {
        "active_provider": active_provider,
        "bhashini_configured": bhashini_configured,
        "requires_confirmation_on_low_confidence": True,
        "honest_capability_notice": (
            "Browser Web Speech API handles live microphone transcription and text-to-speech locally via Chromium/Edge services. "
            "Regional accent and mixed-language accuracy depends on your browser/OS voice packs. Always review or edit the "
            "transcribed text if something sounds misheard, or type directly anytime."
        ),
        "languages": LANGUAGE_SPEECH_CONFIG,
    }
