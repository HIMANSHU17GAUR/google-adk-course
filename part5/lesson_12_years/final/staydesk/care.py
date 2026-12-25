"""What StayDesk does when one of its parts is ill."""

import logging
from asyncio import CancelledError

from google.adk.models import LlmResponse
from google.adk.plugins import BasePlugin

from .handover import call_a_person, speak
from .library import from_the_book
from .switch import kill_switch_is_on

log = logging.getLogger("staydesk")
SHORT_BREAK = "Our assistant takes a short break. "
ILL = {
    "error": "This part of StayDesk does not work right now.",
    "say": "Say so. Guess nothing. Offer to call a person.",
}


class Care(BasePlugin):
    def __init__(self):
        super().__init__(name="care")

    async def before_model_callback(
        self, *, callback_context, llm_request
    ):
        """Did our people switch StayDesk off?"""
        if kill_switch_is_on():
            return plan_b(callback_context)
        return None

    async def on_model_error_callback(
        self, *, callback_context, llm_request, error
    ):
        """No answer, or not in time. The guest gets plan B."""
        if isinstance(error, CancelledError):
            return None  # the guest closed the page: no ticket
        log.error("model: %s", type(error).__name__)
        if callback_context.agent_name != "front_desk":
            return None  # a helper: on_tool_error speaks for it
        return plan_b(callback_context)

    async def on_tool_error_callback(self, *, tool, error, **_):
        """The model gets an honest error, not a crash."""
        if isinstance(error, CancelledError):
            return None  # the guest closed the page
        log.error("tool %s: %s", tool.name, type(error).__name__)
        return ILL


def plan_b(ctx):
    """Without a model: first our hotel book, then a person."""
    parts = ctx.user_content.parts or []
    words = " ".join(p.text or "" for p in parts)
    found = from_the_book(words)
    if found:
        text = SHORT_BREAK + "Our hotel book says: " + found
    else:
        told = call_a_person(ctx.session, "plan_b", words)
        text = SHORT_BREAK + told
    return LlmResponse(content=speak(text))
