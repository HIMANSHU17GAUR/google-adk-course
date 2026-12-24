"""The stand-in model. It plays Gemini, and costs nothing."""

import asyncio
import os
import random
import time

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

QUESTION = "What does a garden-double cost from 8 to 10 January?"
STAY = {
    "room_type": "garden-double",
    "arrive": "2027-01-08",
    "leave": "2027-01-10",
}


WAIT = float(os.getenv("WAIT", "1.5"))  # seconds, for each call
WORK = float(os.getenv("WORK", "0"))  # seconds, for one answer


def calculate(seconds):
    """Work for the processor. Nobody else can run meanwhile."""
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        pass


class Robot(BaseLlm):
    """Two calls for one question: first look, then answer.

    Real StayDesk needed 3.0 seconds for this question.
    So each of the two calls waits about 1.5 seconds.
    """

    model: str = "robot"
    seconds: float = WAIT

    async def generate_content_async(self, request, stream=False):
        wait = self.seconds * random.uniform(0.8, 1.2)
        await asyncio.sleep(wait)
        found = request.contents[-1].parts[-1].function_response
        if found:
            calculate(WORK)
            price = found.response["total_rs"]
            part = types.Part(text=f"It costs {price:,} rupees.")
        else:
            call = types.FunctionCall(
                name="check_rooms", args=STAY
            )
            part = types.Part(function_call=call)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )
