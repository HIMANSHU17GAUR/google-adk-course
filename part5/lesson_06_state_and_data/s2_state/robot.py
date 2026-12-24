"""A stand-in model: a robot plays the model. No cost."""

import logging

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

# A robot counts no tokens. ADK would warn us at each answer.
logging.getLogger("google_adk").setLevel("ERROR")


def says(text):
    """An answer in words."""
    part = types.Part(text=text)
    return LlmResponse(
        content=types.Content(role="model", parts=[part])
    )


def calls(tool, **args):
    """An answer that asks for a tool."""
    call = types.FunctionCall(name=tool, args=args)
    part = types.Part(function_call=call)
    return LlmResponse(
        content=types.Content(role="model", parts=[part])
    )


class Robot(BaseLlm):
    """It cannot think. It only shows what it was given."""

    model: str = "stand-in model"

    async def generate_content_async(self, request, stream=False):
        got = len(request.contents)
        yield says(f"I was given {got} message(s) of this chat.")
