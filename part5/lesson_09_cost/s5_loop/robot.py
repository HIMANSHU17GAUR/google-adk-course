"""A stand-in model that never finishes: it always calls a tool.

In Part 4 a real agent read page after page. 10 calls needed
15,649 tokens and 41 calls 168,348. These two numbers fit to:
700 input tokens at the start, 164 more with every call, and
about 125 output tokens for each call.
"""

import logging

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types
from prices import cents

# ADK writes a long report into the log. Here: only our table.
logging.getLogger("google_adk").setLevel("CRITICAL")
START, MORE, WROTE = 700, 164, 125
MODEL = "gemini-3.5-flash"


class Looper(BaseLlm):
    model: str = "stand-in"
    tool: str = "read_page"
    calls: int = 0
    stop_after: int | None = None  # None: it never stops

    async def generate_content_async(self, request, stream=False):
        self.calls += 1
        part = types.Part(text="Done.")
        done = sum(c.role == "model" for c in request.contents)
        if self.stop_after is None or done < self.stop_after:
            call = types.FunctionCall(name=self.tool, args={})
            part = types.Part(function_call=call)
        words = types.Content(role="model", parts=[part])
        yield LlmResponse(content=words)


def bill(calls, cache=False):
    """Tokens and US cents for so many calls in one loop."""
    tokens = total = before = 0
    for number in range(calls):
        read = START + MORE * number
        hit = before if cache and before >= 4_096 else 0
        total += cents(MODEL, read, WROTE, hit)
        tokens += read + WROTE
        before = read
    return tokens, total
