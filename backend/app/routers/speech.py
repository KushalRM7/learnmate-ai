"""Speech & Language metadata endpoints."""

from fastapi import APIRouter
from app.services.language_service import EXTENSIBLE_LANGUAGES, SUPPORTED_LANGUAGES
from app.services.speech_service import get_speech_capabilities

router = APIRouter(prefix="/api/speech", tags=["speech"])


@router.get("/capabilities")
def speech_capabilities():
    return {
        "speech": get_speech_capabilities(),
        "supported_languages": list(SUPPORTED_LANGUAGES.values()),
        "extensible_languages": EXTENSIBLE_LANGUAGES,
    }
