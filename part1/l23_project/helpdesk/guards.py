"""Guardrails for the help desk."""
import re

from google.adk.models import LlmResponse
from google.genai import types

CARD = re.compile(r"\b(?:\d[ -]?){13,16}\b")


def last_user_text(llm_request) -> str:
    """The latest text the user typed (skips tool results)."""
    for c in reversed(llm_request.contents or []):
        texts = [p.text for p in c.parts or [] if p.text]
        if c.role == "user" and texts:
            return " ".join(texts)
    return ""


def block_card_numbers(callback_context, llm_request):
    """Never send card numbers to the model."""
    if CARD.search(last_user_text(llm_request)):
        return LlmResponse(content=types.Content(
            role="model", parts=[types.Part(text=(
                "Please don't share card numbers. I never "
                "need them to help you."))]))
    return None
