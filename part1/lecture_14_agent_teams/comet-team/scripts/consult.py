"""A small model works, and asks a strong one when it gets difficult."""

import asyncio
import sys
import time
import warnings

warnings.filterwarnings("ignore")
from google.adk.agents import Agent
from google.adk.tools.model_consult import ModelConsultTool

from agents.comet.team import SMALL
from scripts.helper import Talk

STRONG = "gemini-4-neon"
RULES = """You answer questions about contracts at Comet, an internet company. The rules:
- A contract runs 24 months. To end it, the letter must be here at least 3 months before the end.
- Is the letter late? Then the contract runs 6 more months, again and again, and the 3 months count again.
- Moving to an address without Comet: the contract ends 2 months after the letter, always at the end of that month, but not before the day of moving.
- The router is a present after 18 paid months. Before that, it costs 4 euros for each month that is missing.
Answer with the last day of the contract and the price of the router. One sentence."""
CASES = [
    ("I have paid 10 months. What does the router cost if I leave now?", "32"),
    ("I want to end my contract. When must my letter be here?", "3 months|three months"),
    ("My contract began on 1 March 2025. My letter was here on 15 December 2026. When does it end, and what does the router cost?", "31 August 2027|August 31"),
    ("My contract began on 1 June 2024. My letter was here on 5 September 2026. When does it end, and what does the router cost?", "31 May 2027|May 31"),
]

WHEN = """Does the customer give a date, and you have to find the end of the contract? Then call model_consult first, and use its answer.
Every other question is easy. Answer it yourself, at once."""


def team() -> dict:
    return {"1 the small model alone": Agent(name="small", model=SMALL, instruction=RULES),
            "2 small, may ask the strong one": Agent(name="asks", model=SMALL, instruction=RULES, tools=[
                ModelConsultTool(model=STRONG, thinking_level="low", max_uses=1)]),
            "3 small, asks only for dates": Agent(name="dates", model=SMALL, instruction=RULES, tools=[
                ModelConsultTool(model=STRONG, thinking_level="low", max_uses=1, executor_instruction=WHEN)]),
            "4 the strong model alone": Agent(name="strong", model=STRONG, instruction=RULES),
            "5 a small front desk, a strong expert": Agent(
                name="desk", model=SMALL, instruction=RULES + "\nIs there a date in the question? Then hand it over to the expert.",
                sub_agents=[Agent(name="expert", model=STRONG, instruction=RULES,
                                  description="Finds the last day of a contract. For every question with a date.")])}


async def main():
    for name, agent in team().items():
        if sys.argv[1:] and name[0] not in sys.argv:
            continue
        print("\n" + name)
        for question, good in CASES:
            start = time.perf_counter()
            results = await asyncio.gather(*(Talk(agent).say(question) for _ in range(5)))
            seconds = time.perf_counter() - start
            asked = sum("consult" in " ".join(result.path) for result in results)
            right = sum(any(word in result.text for word in good.split("|")) for result in results)
            print(f"   {question[:58]:<60} right: {right} of 5   asks: {asked}   {seconds:4.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
