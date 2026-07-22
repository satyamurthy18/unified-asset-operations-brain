from typing import List, Optional

import google.generativeai as genai

from config.settings import settings


class GeminiService:
    """Wrapper around Google's Gemini model with graceful fallback."""

    def __init__(self):
        self._configured = bool(settings.GEMINI_API_KEY)
        if self._configured:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(model_name="gemini-2.0-flash")
        else:
            self.model = None

    def generate(
        self,
        query: str,
        context: Optional[str] = None,
        history: Optional[List[dict]] = None,
    ) -> str:
        if not self._configured or self.model is None:
            raise RuntimeError("GEMINI_API_KEY not configured")

        prompt = self._build_prompt(query=query, context=context, history=history)
        response = self.model.generate_content(prompt)
        return response.text

    def _build_prompt(
        self,
        query: str,
        context: Optional[str],
        history: Optional[List[dict]],
    ) -> str:
        parts = ["You are Unified Asset & Operations Brain — an industrial knowledge intelligence AI."]
        if context:
            parts.append("\nRetrieved Context:\n")
            parts.append(context)
        if history:
            parts.append("\nConversation History:\n")
            for message in history:
                role = message.get("role", "user").capitalize()
                content = message.get("content", "")
                parts.append(f"{role}: {content}")
        parts.append("\nUser Question:\n")
        parts.append(query)
        parts.append(
            "\nAnswer accurately using only the supplied context. "
            "Cite equipment tags and document sources. State gaps explicitly."
        )
        return "\n".join(parts)
