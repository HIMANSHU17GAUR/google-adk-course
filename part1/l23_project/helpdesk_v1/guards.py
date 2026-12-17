"""Guardrails for the help desk."""
import re

from google.adk.models import LlmResponse
from google.genai import types

CARD = re.compile(r"\b(?:\d[ -]?){13,16}\b")


def block_card_numbers(callback_context, llm_request):
    """Never send card numbers to the model."""
    contents = llm_request.contents
    parts = (contents[-1].parts or []) if contents else []
    if CARD.search(" ".join(p.text or "" for p in parts)):
        return LlmResponse(content=types.Content(
            role="model", parts=[types.Part(text=(
                "Please don't share card numbers. I never "
                "need them to help you."))]))
    return None
