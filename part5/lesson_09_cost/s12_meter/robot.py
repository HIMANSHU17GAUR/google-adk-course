"""A stand-in model. It plays the recorded calls again."""

import tomllib
from pathlib import Path

from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

FILE = Path(__file__).with_name("calls.toml")
CHATS = tomllib.loads(FILE.read_text())["chat"]
FLASH = "gemini-3.5-flash"  # it made the recorded numbers


def used(read, thought, said, cached=0):
    """The same form that Gemini fills in after each call."""
    return types.GenerateContentResponseUsageMetadata(
        prompt_token_count=read,
        cached_content_token_count=cached or None,
        thoughts_token_count=thought,
        candidates_token_count=said,
        total_token_count=read + thought + said,
    )


def answer(part, usage, **more):
    words = types.Content(role="model", parts=[part])
    return LlmResponse(
        content=words,
        usage_metadata=usage,
        model_version=FLASH,
        **more,
    )


class Robot(BaseLlm):
    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        says = request.contents[0].parts[0].text
        done = sum(c.role == "model" for c in request.contents)
        chat = next(c for c in CHATS if c["says"] == says)
        tool, *tokens = chat["calls"][done]
        call = types.FunctionCall(name=tool, args={})
        part = types.Part(text="Of course.")
        if tool:
            part = types.Part(function_call=call)
        yield answer(part, used(*tokens))
