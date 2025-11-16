"""Helper per interagire con Gemini e isolare la logica LLM."""
from __future__ import annotations

import os
from typing import Optional

from google import genai


class GeminiClient:
    """Wrapper minimale del client Gemini per domande testuali."""

    def __init__(self, *, api_key: Optional[str] = None, model_name: str = "gemini-2.5-flash") -> None:
        env_key = os.getenv("GEMINI_API_KEY")
        key = api_key or env_key
        if not key:
            raise ValueError("Gemini API key non configurata.")

        self.model_name = model_name
        # Quando non passiamo l'API key, il client userà la variabile GEMINI_API_KEY.
        self._client = genai.Client(api_key=key) if api_key else genai.Client()

    def ask(self, question: str) -> str:
        question = question.strip()
        if not question:
            raise ValueError("La domanda non può essere vuota.")

        try:
            response = self._client.models.generate_content(
                model=self.model_name,
                contents=question,
            )
        except Exception as exc:  # pragma: no cover - dipende dal client esterno
            raise RuntimeError("Richiesta a Gemini fallita.") from exc

        text: Optional[str] = getattr(response, "text", None)
        if not text:
            raise RuntimeError("Gemini non ha fornito una risposta testuale.")
        return text.strip()
