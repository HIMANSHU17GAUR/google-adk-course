"""The stand-in model. A few simple rules play Gemini.

The waits come from one real run with Gemini (the video about
speed). Only the 4.5 seconds of the reader are a guess.
"""

import asyncio
import logging

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

logging.getLogger("google_adk").setLevel(logging.ERROR)
STAY = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
}


def tokens(request, part):
    """Not a real count: we say that 4 letters are 1 token."""
    read = sum(len(str(c.parts)) for c in request.contents) // 4
    said = len(str(part.text or part.function_call.args)) // 4
    return types.GenerateContentResponseUsageMetadata(
        prompt_token_count=read,
        candidates_token_count=said,
        total_token_count=read + said,
    )


def call(tool, **args):
    wish = types.FunctionCall(name=tool, args=args)
    return types.Part(function_call=wish)


def think(last):
    """What to do next, and how many seconds Gemini needs."""
    if last.function_response:
        got = last.function_response.response
        if "error" in got:
            return 1.4, types.Part(text="I cannot see it now.")
        if "total_rs" in got:
            text = f"It costs Rs {got['total_rs']:,}."
            return 1.4, types.Part(text=text)
        return 1.4, types.Part(text=got.get("result", "Done."))
    if "Section:" in last.text:  # the reader reads
        return 4.5, types.Part(text=last.text.split("\n")[-1])
    if "dog" in last.text:
        return 1.5, call("answering", request=last.text)
    if "person" in last.text:
        return 1.3, call("hand_over", wish=last.text)
    return 1.3, call("check_rooms", **STAY)


class Robot(BaseLlm):
    model: str = "stand-in"
    speed: float = 1  # 10 = ten times as fast

    async def generate_content_async(self, request, stream=False):
        wait, part = think(request.contents[-1].parts[-1])
        await asyncio.sleep(wait / self.speed)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part]),
            usage_metadata=tokens(request, part),
            finish_reason=types.FinishReason.STOP,
        )
