"""The stand-in model. It plays Gemini, and it cannot think."""

import logging
import os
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

STAY = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
}


class Robot(BaseLlm):
    """'Book for Asha Rao, ...' becomes a call of booking."""

    model: str = "stand-in model"

    async def generate_content_async(self, request, stream=False):
        last = request.contents[-1].parts[-1]
        if done := last.function_response:
            text = done.response.get("status", "Not booked.")
            part = types.Part(text=text)
        else:
            name, email = last.text[9:].split(", ")
            form = {**STAY, "name": name, "email": email}
            call = types.FunctionCall(name="booking", args=form)
            part = types.Part(function_call=call)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )
