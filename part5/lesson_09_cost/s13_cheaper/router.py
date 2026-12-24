"""Easy questions go to a cheaper model. A rule in code decides,
so the decision itself costs nothing."""

import re

FLASH = "gemini-3.5-flash"
LITE = "gemini-3.5-flash-lite"
EASY = re.compile(
    r"\b(breakfast|parking|wifi|dog|pool|leave the room)\b", re.I
)
HARD = re.compile(
    r"\b(book|cancel|refund|paid|money|cold|broken|and)\b", re.I
)


def model_for(text):
    """In doubt always the better model."""
    if len(text) < 60 and EASY.search(text):
        if not HARD.search(text):
            return LITE
    return FLASH


def choose_model(callback_context, llm_request):
    """A before_model_callback. It changes only this request."""
    text = callback_context.user_content.parts[0].text or ""
    llm_request.model = model_for(text)
