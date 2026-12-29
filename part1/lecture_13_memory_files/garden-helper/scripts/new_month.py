"""The same summer, but each month is a new conversation. Only the notebook goes from month to month."""

import asyncio
import re
import sys

from google.adk.agents import Agent
from google.adk.tools import preload_memory

from agents.garden_helper.notebook import RULES, Notebook
from scripts.helper import APP, Shop
from scripts.summer import EXAM, SUMMER


DATES = "\nThe customer says today, tomorrow or this week? Write the real day or month, if you know it. If not, leave it out."


async def main():
    notebook, tokens = Notebook(":memory:", RULES + DATES if "--dates" in sys.argv else RULES), 0
    agent = Agent(name="diary", model="gemini-3.5-flash-lite", tools=[preload_memory],
                  instruction="You are the garden helper of a small shop. Give practical advice in four or five sentences. Never invent facts.")
    shop = Shop(agent, memory=notebook)
    for month in range(4):
        for sentence in SUMMER[10 * month:10 * month + 10]:
            last = sum((await shop.say("nora", f"month {month}", sentence)).tokens)
            tokens += last
        await notebook.add_session_to_memory(await shop.session("nora", f"month {month}"))
    print("\n".join(text for _, _, text, _ in notebook.facts(APP, "nora")), "\n")
    right = 0
    for question, answer in EXAM:
        text = (await shop.say("nora", "exam", question)).text
        good = bool(re.search(answer, text, re.S))
        right += good
        print(f"{'yes' if good else 'NO '}  {question[:50]:<51} {' '.join(text.split())[:54]}")
    print(f"\n{right} of {len(EXAM)} right, {tokens + notebook.tokens:,} tokens in the summer, the last question reads {last:,}")


if __name__ == "__main__":
    asyncio.run(main())
