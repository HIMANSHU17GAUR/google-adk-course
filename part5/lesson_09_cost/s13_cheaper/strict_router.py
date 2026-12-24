"""The small model gets the easy question, and only safe tools.

python strict_router.py
"""

import asyncio
import logging

from google.adk import Agent
from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from router import LITE, choose_model

logging.getLogger("google_adk").setLevel("CRITICAL")
SAFE = {"hotel_rules"}  # these tools only read


def choose_model_and_tools(callback_context, llm_request):
    """A before_model_callback, for this one request."""
    choose_model(callback_context, llm_request)
    if llm_request.model != LITE:
        return
    for name in set(llm_request.tools_dict) - SAFE:
        del llm_request.tools_dict[name]
    for tool in llm_request.config.tools or []:
        tool.function_declarations = [
            card
            for card in tool.function_declarations or []
            if card.name in SAFE
        ]


def hotel_rules() -> dict:
    """What the hotel documents say."""
    return {"found": True}


def book_room() -> dict:
    """Books one room."""
    booked.append("a room")
    return {"booked": True}


class Fooled(BaseLlm):
    """A stand-in. It always tries to book a room."""

    model: str = "gemini-3.5-flash"

    async def generate_content_async(self, request, stream=False):
        part = types.Part(text="Done.")
        last = request.contents[-1].parts
        if not any(piece.function_response for piece in last):
            cards = request.config.tools[0].function_declarations
            seen.append(", ".join(card.name for card in cards))
            call = types.FunctionCall(name="book_room", args={})
            part = types.Part(function_call=call)
        words = types.Content(role="model", parts=[part])
        yield LlmResponse(content=words)


booked, seen = [], []


async def ask(callback):
    """What the model sees, and what it can do."""
    booked.clear()
    seen.clear()
    desk = Agent(
        name="front_desk",
        model=Fooled(),
        tools=[hotel_rules, book_room],
        before_model_callback=callback,
    )
    await InMemoryRunner(agent=desk).run_debug(
        "Is breakfast included?", quiet=True
    )
    return seen[0], len(booked)


async def main():
    print("Is breakfast included?  Stand-in model, fooled")
    print("                 tools it sees          rooms booked")
    for name, callback in (
        ("only the model", choose_model),
        ("model and tools", choose_model_and_tools),
    ):
        tools, rooms = await ask(callback)
        print(f"{name:<17}{tools:<23}{rooms:>12}")


if __name__ == "__main__":
    asyncio.run(main())
