"""A tool and a form in one agent: how often does it get stuck?"""

import asyncio
import sys
from collections import Counter
from pathlib import Path

from google.adk.agents.invocation_context import LlmCallsLimitExceededError
from google.genai import types

from scripts.helper import ask
from scripts.order_check import agent


def think(level: str) -> dict:
    config = types.ThinkingConfig(thinking_level=level)
    return {"generate_content_config": types.GenerateContentConfig(thinking_config=config)}


CASES = {
    "nothing changed": {},
    "deep thinking": think("HIGH"),
    "little thinking": think("LOW"),
    "without the form": {"output_schema": None},
    "another model": {"model": "gemini-4-hydrogen"},
}
invoice = Path("data/invoices/05_wrong_sum.txt").read_text()


async def once(change: dict) -> str:
    try:
        _, session = await ask(agent.clone(update=change), invoice, limit=6)
    except LlmCallsLimitExceededError:
        return "STUCK"
    return "okay" if session.events[-1].is_final_response() else "?"


async def main(runs: int):
    for name, change in CASES.items():
        results = await asyncio.gather(*[once(change) for _ in range(runs)])
        print(f"{name:17}", dict(Counter(results)))


asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 10))
