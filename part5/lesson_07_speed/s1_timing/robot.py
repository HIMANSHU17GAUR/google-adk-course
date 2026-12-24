"""A robot plays the model. It waits like the real one did."""

import asyncio
import logging
import time

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

# ADK warns that a robot counts no tokens. We know that.
logging.getLogger("google_adk").setLevel(logging.ERROR)
DONE = types.FinishReason.STOP  # like Gemini, at the very end


def spoken(text, partial=False):
    part = types.Part(text=text)
    words = types.Content(role="model", parts=[part])
    return LlmResponse(
        content=words,
        partial=partial,
        finish_reason=None if partial else DONE,
    )


def tool_calls(calls):
    parts = [
        types.Part(
            function_call=types.FunctionCall(name=name, args=args)
        )
        for name, args in calls
    ]
    return LlmResponse(
        content=types.Content(role="model", parts=parts),
        finish_reason=DONE,
    )


class Robot(BaseLlm):
    """Each turn is: (seconds until the first word, seconds for
    the rest, a text or a list of tool calls)."""

    model: str = "stand-in"
    turns: list

    async def generate_content_async(self, request, stream=False):
        done = sum(c.role == "model" for c in request.contents)
        first, rest, what = self.turns[done]
        await asyncio.sleep(first)
        if not isinstance(what, str):
            yield tool_calls(what)
            return
        words, start = what.split(" "), time.perf_counter()
        for number, word in enumerate(words, 1):
            if stream:
                yield spoken(word + " ", partial=True)
            due = start + rest * number / len(words)
            await asyncio.sleep(due - time.perf_counter())
        yield spoken(what)
