"""Who calculates: the model or our code? Eight returns with the same three rules."""

import asyncio
import re
from datetime import date

from google.adk.agents import Agent

from scripts.helper import ask

RULES = """You calculate refunds of a shop.
1. A return is possible for 30 days after the delivery. After that, the refund is 0.
2. From day 15 on, we keep 10 percent of the price.
3. We always keep 5.90 euros for the label, but the refund is never below 0."""

CASES = [(129.00, "2026-12-14", "2026-12-26"), (89.90, "2026-11-28", "2026-12-26"),
         (34.95, "2026-12-01", "2026-12-15"), (179.90, "2026-11-25", "2026-12-26"),
         (64.50, "2026-02-13", "2026-03-15"), (5.00, "2026-12-20", "2026-12-26"),
         (249.99, "2026-11-26", "2026-12-26"), (74.30, "2026-01-31", "2026-03-02")]


def calculate_refund(price: float, delivered: str, sent_back: str) -> dict:
    """Calculates the refund in euros. Dates look like 2026-12-26."""
    days = (date.fromisoformat(sent_back) - date.fromisoformat(delivered)).days
    if days > 30:
        return {"days": days, "refund": "0.00 EUR"}
    keep = price * 0.10 if days >= 15 else 0
    return {"days": days, "refund": f"{max(0, price - keep - 5.90):.2f} EUR"}


async def test(name: str, model: str, tools: list) -> None:
    agent = Agent(name="shop", model=model, instruction=RULES + "\nAnswer only with the amount, like 12.34",
                  tools=tools)
    results = await asyncio.gather(*[
        ask(agent, f"Price {p:.2f}, delivered {d}, sent back {s}.") for p, d, s in CASES])
    wrong = []
    for case, result in zip(CASES, results):
        right = float(calculate_refund(*case)["refund"][:-4])
        number = re.search(r"\d+(\.\d+)?", result.text)
        if not number or float(number[0]) != right:
            wrong.append(f"{result.text.strip()[:9]} (right: {right:.2f})")
    seconds = sum(r.seconds for r in results) / len(results)
    print(f"{name:24} {len(CASES) - len(wrong)} of {len(CASES)} right  {seconds:4.1f} s   {', '.join(wrong[:2])}")


async def main():
    await test("small model alone", "gemini-3.5-flash-lite", [])
    await test("bigger model alone", "gemini-3.8-flash", [])
    await test("small model with a tool", "gemini-3.5-flash-lite", [calculate_refund])


asyncio.run(main())
