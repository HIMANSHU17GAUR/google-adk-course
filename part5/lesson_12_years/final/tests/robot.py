"""A stand-in model for the tests. It obeys the guest:
"use booking" calls this tool, "hang" hangs, "error" is ill.
"""

import asyncio
import json
import re

from google.adk.models import BaseLlm, LlmResponse
from google.genai import errors, types

GONE = {"error": {"code": 503, "status": "UNAVAILABLE"}}
WISH = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
    "name": "Asha",
    "email": "asha@example.com",
}
COUNT = types.GenerateContentResponseUsageMetadata(
    total_token_count=100  # invented, a robot has no tokens
)


class Robot(BaseLlm):
    model: str = "stand-in"
    calls: int = 0

    async def generate_content_async(self, request, stream=False):
        self.calls += 1
        parts = [p for c in request.contents for p in c.parts]
        said = [p.text for p in parts if p.text][-1]
        if "hang" in said:
            await asyncio.sleep(3600)
        if "error" in said:
            raise errors.ServerError(503, GONE)
        tool = re.search(r"use (\w+)", said)
        done = parts[-1].function_response
        if tool and (not done or "for ever" in said):
            call = types.FunctionCall(name=tool[1], args=WISH)
            part = types.Part(function_call=call)
        else:
            part = types.Part(text="Done." if done else said)
        if "in pieces" in said:  # like a real stream
            for at in range(0, len(said), 5):
                piece = types.ModelContent(said[at : at + 5])
                yield LlmResponse(content=piece, partial=True)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part]),
            usage_metadata=COUNT,
        )


def say(browser, text, answer_to=None):
    """One message to the real server, and all that comes back."""
    body = {"text": text, "answer_to": answer_to}
    lines = browser.post("/say", json=body).text.split("\n\n")
    return [json.loads(line[6:]) for line in lines if line]
