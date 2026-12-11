"""Modular LLM provider abstraction: Gemini API when configured, plus a clearly labelled offline fallback."""

import json
import re
from typing import Any, Dict, Optional
from app.config import settings


class LLMProvider:
    """Wrapper around Gemini SDK with graceful, honest development fallback."""

    def __init__(self) -> None:
        self._client = None
        if settings.ai_provider == "gemini" and settings.has_gemini_key:
            try:
                from google import genai  # type: ignore

                self._client = genai.Client(api_key=settings.gemini_api_key)
            except Exception:
                self._client = None

    @property
    def is_live_gemini(self) -> bool:
        return self._client is not None

    @property
    def provider_name(self) -> str:
        return f"gemini:{settings.gemini_model}" if self.is_live_gemini else "development_fallback"

    def generate_json(self, prompt: str, system_instruction: str = "") -> Optional[Dict[str, Any]]:
        """Attempt live Gemini structured JSON generation; return None if unavailable or on error."""
        if not self._client:
            return None
        try:
            full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
            response = self._client.models.generate_content(
                model=settings.gemini_model,
                contents=full_prompt,
            )
            text = getattr(response, "text", "") or ""
            return self._extract_json(text)
        except Exception:
            return None

    def generate_text(self, prompt: str, system_instruction: str = "") -> Optional[str]:
        """Attempt live Gemini text generation; return None if unavailable or on error."""
        if not self._client:
            return None
        try:
            full_prompt = f"{system_instruction}\n\n{prompt}" if system_instruction else prompt
            response = self._client.models.generate_content(
                model=settings.gemini_model,
                contents=full_prompt,
            )
            text = (getattr(response, "text", "") or "").strip()
            return text or None
        except Exception:
            return None

    @staticmethod
    def _extract_json(raw_text: str) -> Optional[Dict[str, Any]]:
        if not raw_text:
            return None
        cleaned = raw_text.strip()
        fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
        if fence_match:
            cleaned = fence_match.group(1).strip()
        try:
            parsed = json.loads(cleaned)
            return parsed if isinstance(parsed, dict) else None
        except Exception:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1 and end > start:
                try:
                    parsed = json.loads(cleaned[start : end + 1])
                    return parsed if isinstance(parsed, dict) else None
                except Exception:
                    return None
            return None


llm_provider = LLMProvider()
