"""Rules in code. They hold even when the model is fooled."""

import re

from google.adk.models import LlmResponse
from google.adk.plugins import BasePlugin
from google.genai import types

MAX_BOOKINGS = 3  # in one chat; more is a job for a person
MAX_CALLS = 15  # model calls for one message
NO_LINKS = "I may not send links or bank details here."
EMAIL = re.compile(r"\S+@\S+")
# Our hotel documents have no links and no bank accounts.
FOREIGN = re.compile(
    r"https?:|www\.|\w\.(com|net|org|io)\b|\biban\b|\bupi\b", re.I
)


def is_clean(text):
    return FOREIGN.search(EMAIL.sub("", text)) is None


class NoLinks(BasePlugin):
    """The last look at each text before the guest sees it."""

    def __init__(self):
        super().__init__(name="no_links")
        self.said = {}  # an answer comes in small pieces

    async def after_model_callback(
        self, *, callback_context, llm_response
    ):
        content = llm_response.content
        parts = (content and content.parts) or []
        words = "".join(p.text or "" for p in parts)
        turn = callback_context.invocation_id
        if llm_response.partial:  # a link can be cut in two
            words = self.said.get(turn, "") + words
            self.said[turn] = words
        else:
            self.said.pop(turn, None)
        if is_clean(words):
            return None
        end = "" if llm_response.partial else NO_LINKS
        part = types.Part(text=end)
        return LlmResponse(
            content=types.Content(role="model", parts=[part]),
            partial=llm_response.partial,
        )
