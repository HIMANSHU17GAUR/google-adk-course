"""Stand-in models: robots play Gemini. They cannot think."""

import json
import logging
import os
import re
import sys
from pathlib import Path

# A wall. If we forget a robot, the call ends on this laptop.
os.environ["GOOGLE_API_KEY"] = "not-a-key"
os.environ["GOOGLE_GEMINI_BASE_URL"] = "http://127.0.0.1:9"
logging.getLogger("google_adk").setLevel("ERROR")
# StayDesk itself is in the folder s1_record, next to this one.
sys.path.append(str(Path(__file__).parents[1] / "s1_record"))

from google.adk.models import BaseLlm, LlmResponse  # noqa: E402
from google.genai import types  # noqa: E402

STAY = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
}
ASHA = {"name": "Asha", "email": "asha@example.com"}
SEAVIEW = {"hotel": "seaview"}
PLAN = {  # a word of the guest: the tool, and its form
    "cost": ("check_rooms", STAY),
    "book": ("booking", {**STAY, **ASHA}),
    "breakfast": ("answering", SEAVIEW),
    "dog": ("answering", SEAVIEW),
    "gym": ("answering", SEAVIEW),
    "twice": ("hand_over", {"reason": "money", "wish": "refund"}),
}
DETAIL = " Garden has a beautiful, peaceful courtyard."


def answer(text=None, call=None):
    part = types.Part(text=text, function_call=call)
    words = types.Content(role="model", parts=[part])
    return LlmResponse(content=words)


def in_words(tool, found):
    """The result of a tool, as a sentence."""
    if tool == "check_rooms":
        return f"The stay costs {found['total_rs']:,} rupees."
    if tool == "booking" and found["booked"]:
        price = f"{found['total_rs']:,} rupees"
        return f"Booked: {found['id']}, {price}."
    if tool == "booking":
        return "I have not booked anything."
    return found.get("answer") or found["say"]


class Robot(BaseLlm):
    """Plays the front desk: first a tool, then a sentence."""

    model: str = "stand-in model"

    async def generate_content_async(self, request, stream=False):
        last = request.contents[-1].parts[-1]
        if done := last.function_response:
            text = in_words(done.name, done.response)
            # This is what the real Gemini did with this rule.
            if (
                "one nice detail"
                in request.config.system_instruction
            ):
                text += DETAIL
            yield answer(text)
            return
        for word, (tool, form) in PLAN.items():
            if word in last.text:
                form = dict(form)
                if tool == "answering":
                    form["question"] = last.text
                call = types.FunctionCall(name=tool, args=form)
                yield answer(call=call)
                return
        yield answer("I am StayDesk, a computer program.")


class Reader(BaseLlm):
    """Plays the reader: gives back the first section."""

    model: str = "stand-in reader"

    async def generate_content_async(self, request, stream=False):
        text = request.contents[-1].parts[-1].text
        section = re.search(r"\[(.+)\]\n(.+)", text)
        key, body = section.groups() if section else ("", "")
        said = {"found": bool(key), "answer": body, "source": key}
        yield answer(json.dumps(said))
