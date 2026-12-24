"""The stand-in model: calls the first booking tool it can see."""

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

WISH = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
    "name": "Asha",
    "email": "asha@example.com",
    "contact": "asha@example.com",  # only some forms ask for it
}


class Robot(BaseLlm):
    model: str = "stand-in model"

    async def generate_content_async(self, request, stream=False):
        last = request.contents[-1].parts[-1]
        visible = [
            form
            for tool in request.config.tools
            for form in tool.function_declarations
        ]
        if last.text and "book" in last.text:
            form = visible[0]
            asked = form.parameters_json_schema["properties"]
            call = types.FunctionCall(
                name=form.name, args={k: WISH[k] for k in asked}
            )
            part = types.Part(function_call=call)
        else:
            part = types.Part(text="Thank you.")
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )
