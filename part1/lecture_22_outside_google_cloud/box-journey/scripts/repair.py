"""The mistakes of the small model, before and after a little help: python -m scripts.repair"""

import asyncio
import os
import re

os.environ["MODEL"] = "house"

from google.adk.runners import InMemoryRunner  # noqa: E402

from agents.company_desk.agent import root_agent  # noqa: E402
from common import shop  # noqa: E402

QUESTIONS = ["order nr A 1001 where", "May I fly first class?", "Please cancel order A-1002."]

WISH = re.compile(r"\b(cancel|refund|restart|delete|pay)\b", re.I)  # nobody can do this here, so no model has to think


def find_order(number: str) -> dict:
    """Finds an order of a customer. The number looks like A-1001."""
    found = re.search(r"([A-Z])\W*(\d+)", number.upper())  # "a 1001", "A1001", "nr. A-1001"
    return shop.find_order(f"{found[1]}-{found[2]}" if found else number)


async def ask(text, tries):
    for _ in range(tries):
        events = await InMemoryRunner(agent=root_agent, app_name="desk").run_debug(text, quiet=True)
        answer = "".join(p.text or "" for p in events[-1].content.parts if not p.thought).strip()
        if answer:
            return answer
    return "(no answer)" if tries == 1 else "I didn't understand that. Please ask Mia."


async def main():
    for step, tries in (("before", 1), ("after", 2)):
        if step == "after":
            root_agent.find_agent("orders").tools = [find_order]
        print(f"--- {step} ---")
        for q in QUESTIONS:
            wish = step == "after" and WISH.search(q)
            answer = "I can't do that. I can only read." if wish else await ask(q, tries)
            print(f"omar: {q}\n   -> {answer}", flush=True)


asyncio.run(main())
