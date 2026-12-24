"""What does the model read before it can answer?

python what_it_reads.py
A robot plays the model. It only counts the characters.
"""

import asyncio
import logging
import os

os.environ.setdefault("GOOGLE_API_KEY", "nobody-is-called")

from google.adk.models import BaseLlm, LlmResponse
from google.adk.runners import InMemoryRunner
from google.genai import types
from staydesk.agent import root_agent

logging.getLogger("google_adk").setLevel(logging.ERROR)
SEEN = []  # what each call of the model had to read


def size(things):
    """Characters, without the empty fields."""
    return sum(
        len(t.model_dump_json(exclude_none=True)) for t in things
    )


class Counter(BaseLlm):
    model: str = "stand-in"

    async def generate_content_async(self, request, stream=False):
        cards = request.config.tools[0].function_declarations
        rules = len(request.config.system_instruction)
        SEEN.append((rules, size(cards), size(request.contents)))
        text = "A double room is free. It is Rs 6,500 a night."
        part = types.Part(text=text)
        yield LlmResponse(
            content=types.Content(role="model", parts=[part])
        )


async def main():
    root_agent.model = Counter()
    runner = InMemoryRunner(agent=root_agent)
    questions = ["Is a double room free on 10 January?"] * 40
    await runner.run_debug(questions, quiet=True)
    print("stand-in model, the real StayDesk; characters")
    print("question   rules   tool cards   chat     all  ~tokens")
    for number in (1, 10, 40):
        rules, cards, chat = SEEN[number - 1]
        total = rules + cards + chat
        print(f"{number:>5}{rules:>11,}{cards:>13,}{chat:>7,}"
              f"{total:>8,}{total / 4:>9,.0f}")


if __name__ == "__main__":
    asyncio.run(main())
