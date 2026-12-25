"""The stand-in model. A few simple rules play Gemini.

The set `broken` says which part is ill at this moment.
"""

import asyncio
import json
import re

from google.adk.models import BaseLlm, Gemini, LlmResponse
from google.genai import errors, types

broken = set()  # "model", "slow", "search", "database"
GONE = {"error": {"code": 503, "status": "UNAVAILABLE"}}
CANNOT = "I cannot see it now. Shall I call a person?"
STAY = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
}


def turn(**what):
    parts = [types.Part(**what)]
    return LlmResponse(
        content=types.Content(role="model", parts=parts)
    )


def call(tool, **args):
    wish = types.FunctionCall(name=tool, args=args)
    return turn(function_call=wish)


def think(last):
    """What would Gemini say or do next?"""
    if last.function_response:
        got = last.function_response.response
        if "error" in got:
            return turn(text=CANNOT)
        if "total_rs" in got:
            return turn(text=f"It costs Rs {got['total_rs']:,}.")
        return turn(text=got.get("answer") or got["say"])
    if "Sections:" in last.text:  # the reader takes the first one
        found = re.search(r"\[(.+?)\]\n(.+)", last.text)
        key, text = found.groups()
        answer = {"found": True, "answer": text, "source": key}
        return turn(text=json.dumps(answer))
    if "breakfast" in last.text:
        ask = {"hotel": "seaview", "question": last.text}
        return call("answering", **ask)
    return call("check_rooms", **STAY)


class Robot(BaseLlm):
    model: str = "stand-in"
    seconds: float = 0.3  # for one call

    async def generate_content_async(self, request, stream=False):
        slow = "slow" in broken
        await asyncio.sleep(3600 if slow else self.seconds)
        if "model" in broken:
            raise errors.ServerError(503, GONE)
        yield think(request.contents[-1].parts[-1])


def play(robot=None):
    """Every agent of StayDesk uses the class Gemini. We change
    the class, so that no copy of an agent is forgotten."""
    robot = robot or Robot()

    def ask(self, request, stream=False):
        return robot.generate_content_async(request, stream)

    Gemini.generate_content_async = ask


def meaning(texts, task):
    """Plays the embedding model: it only counts letters."""
    if "search" in broken:
        raise errors.ServerError(503, GONE)
    abc = "abcdefghijklmnopqrstuvwxyz"
    return [[t.lower().count(c) + 1 for c in abc] for t in texts]
