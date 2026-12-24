"""The stand-in model: the right numbers, in changing words."""

import logging
import os
import random
import sys
from pathlib import Path

# A wall. If we forget the robot, the call ends on this laptop.
os.environ["GOOGLE_API_KEY"] = "not-a-key"
os.environ["GOOGLE_GEMINI_BASE_URL"] = "http://127.0.0.1:9"
logging.getLogger("google_adk").setLevel("CRITICAL")
# StayDesk itself is in the folder s1_record, next to this one.
sys.path.append(str(Path(__file__).parents[1] / "s1_record"))

from google.adk.models import BaseLlm, LlmResponse  # noqa: E402
from google.genai import types  # noqa: E402

WAYS = (
    "That is Rs {:,} for your stay.",
    "Your stay costs Rs {:,}.",
    "With pleasure! The price is Rs {:,}.",
)


class Robot(BaseLlm):
    """The guest writes the call: check_rooms, room, dates."""

    model: str = "stand-in model"

    async def generate_content_async(self, request, stream=False):
        last = request.contents[-1].parts[-1]
        if done := last.function_response:
            total = done.response.get("total_rs")
            text = random.choice(WAYS).format(total or 0)
            if not total:
                text = "Sorry, I cannot offer these dates."
            part = types.Part(text=text)
        else:
            tool, room, arrive, leave, *more = last.text.split()
            form = {"arrive": arrive, "leave": leave}
            form["room_type"] = room
            if tool == "booking":
                form |= {"name": more[0], "email": more[1]}
            call = types.FunctionCall(name=tool, args=form)
            part = types.Part(function_call=call)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )
