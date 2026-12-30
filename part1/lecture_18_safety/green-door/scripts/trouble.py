"""Our own guard has a bug, or it is slow: python -m scripts.trouble bug | safe | slow"""

import asyncio
import sys
import time

from google.adk.models import LlmResponse
from google.genai import types

from agents.front_desk.agent import root_agent
from scripts.ask import talk


def with_a_bug(callback_context, llm_request):
    """The bug: after a tool, the last item has no text. Then text is None."""
    text = llm_request.contents[-1].parts[0].text
    if "1111" in text:
        return LlmResponse(content=types.ModelContent("Please don't send card numbers."))


def never_open(guard):
    """Puts a safe frame around a guard. If the guard breaks, the door stays closed."""

    def safe(callback_context, llm_request):
        try:
            return guard(callback_context, llm_request)
        except Exception as error:
            print(f"            [the guard is broken: {error}]")
            return LlmResponse(
                content=types.ModelContent(
                    "I'm sorry, I can't answer at the moment. Please call us."
                )
            )

    return safe


async def slow(callback_context, llm_request):
    await asyncio.sleep(2)


WAYS = {"bug": with_a_bug, "safe": never_open(with_a_bug), "slow": slow}


async def main(way: str):
    agent = root_agent.model_copy(update={"before_model_callback": WAYS[way]})
    start = time.time()
    try:
        await talk(agent, "Hello! When is my appointment?")
    except Exception as error:
        print(f"\nThe whole conversation has stopped: {type(error).__name__}: {error}")
    print(f"            after {time.time() - start:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "bug"))
