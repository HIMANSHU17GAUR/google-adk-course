"""Answers that a person wrote before. No model, no waiting."""

import re

from google.genai import types

# the button: the section in our documents, and the answer
PREPARED = {
    "When can I check in?": (
        "Arrival and departure",
        "Seaview: from 14:00. Garden: from 13:00.",
    ),
    "Can I bring my dog?": (
        "Pets",
        "Seaview: up to 10 kg, only in double rooms, Rs 800 a"
        " night. Garden: only guide dogs.",
    ),
    "When is breakfast?": (
        "Breakfast",
        "Seaview: 7:00 to 10:30. Garden: 6:30 to 10:00.",
    ),
}


def clean(text):
    """Small letters, and no signs."""
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()


READY = {clean(q): answer for q, (_, answer) in PREPARED.items()}


def prepared(callback_context):
    """The same question: our answer. Any other: the model."""
    parts = callback_context.user_content.parts
    asked = clean(" ".join(p.text or "" for p in parts))
    if answer := READY.get(asked):
        part = types.Part(text=answer)
        return types.Content(role="model", parts=[part])
    return None
