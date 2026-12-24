"""A circuit breaker for the model, as a small ADK plugin.

closed: all is well, every guest may ask the model
open:   the model is ill, nobody asks it for some seconds
test:   one guest may try, all others still wait
"""

import time

from google.adk.models import LlmResponse
from google.adk.plugins import BasePlugin
from google.genai import types

SORRY = (
    "Our assistant takes a short break. "
    "Please call the front desk, or try again in a minute."
)


def sorry():
    part = types.Part(text=SORRY)
    return LlmResponse(
        content=types.Content(role="model", parts=[part]),
        custom_metadata={"from": "breaker"},
    )


class Breaker(BasePlugin):
    def __init__(self, limit=3, pause=2.0, clock=time.monotonic):
        super().__init__(name="breaker")
        self.limit = limit  # so many errors in a row
        self.pause = pause  # seconds without any call
        self.clock = clock
        self.errors = 0
        self.closed_until = 0  # then one guest may test

    async def before_model_callback(self, **_):
        """May this guest ask the model?"""
        if self.errors < self.limit:
            return None  # yes
        if self.clock() < self.closed_until:
            return sorry()  # no, and we say it at once
        self.closed_until = self.clock() + self.pause
        return None  # you are the test, the others wait

    async def on_model_error_callback(self, **_):
        self.errors += 1
        self.closed_until = self.clock() + self.pause
        return sorry()

    async def after_model_callback(self, *, llm_response, **_):
        """A real answer: the model is healthy again."""
        if not llm_response.custom_metadata:
            self.errors = 0
