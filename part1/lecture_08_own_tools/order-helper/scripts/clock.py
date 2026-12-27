"""What date is today? Three models without a clock, and one with a clock."""

import asyncio
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from google.adk.agents import Agent

from scripts.helper import ask


def get_today() -> dict:
    """Gives the date of today. Use it for every question with a date in it."""
    now = datetime.now(ZoneInfo("Europe/Lisbon"))
    return {"today": now.date().isoformat(), "weekday": now.strftime("%A")}


DELIVERED = date.today() - timedelta(days=12)
QUESTION = (f"My jacket was delivered on {DELIVERED:%d %B %Y}. I can send it back for 30 days. "
            "How many days do I have left? Answer with today's date and the number of days.")


async def test(model: str, tools: list) -> None:
    agent = Agent(name="shop", model=model, tools=tools,
                  instruction="You answer customers. Never ask back. Max 20 words.")
    result = await ask(agent, QUESTION)
    print(f"{model:22} {'clock   ' if tools else 'no clock'}  {result.text.strip()[:76]}")


async def main():
    print(f"right answer: {date.today()}, 18 days\n")
    for model in ("gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-4-neon"):
        await test(model, [])
    await test("gemini-3.5-flash-lite", [get_today])


asyncio.run(main())
