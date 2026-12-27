"""A big result or a small one? Both go into the history, and you pay again and again."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask

BIG = {
    "order_id": "A-1043", "status": "on the way", "arrives": "2026-12-29",
    "customer": {"name": "Ben Okafor", "birthday": "1988-04-02", "phone": "+44 555 0102",
                 "email": "ben@example.com", "newsletter": True, "notes": "called twice, was angry"},
    "history": [{"time": f"2026-12-{day:02}T08:00:00Z", "place": f"Hub {day}", "scanner": f"SC-{day * 77}",
                 "event": "PARCEL_SCANNED", "employee": f"E-{day * 13}", "temperature": 7 + day % 5}
                for day in range(1, 27) for _ in range(2)],
    "warehouse": {f"shelf_{n}": {"zone": "B", "camera": n * 3, "battery": 90 - n} for n in range(20)},
}


def get_order_big(order_id: str) -> dict:
    """Shows the status of one order."""
    return BIG

def get_order_small(order_id: str) -> dict:
    """Shows the status of one order."""
    return {"status": BIG["status"], "arrives": BIG["arrives"]}


QUESTIONS = ["Where is A-1043?", "Will it arrive this year?", "Can I pay by card?",
             "Do you also sell tents?", "Thank you, bye!"]


async def main():
    for tool in (get_order_big, get_order_small):
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[tool],
                      instruction="You answer customers of an outdoor shop. Max 20 words.")
        result = await ask(agent, *QUESTIONS)
        print(f"{tool.__name__:16} {result.model_calls} model calls  "
              f"{result.tokens_in:6} tokens in  {result.seconds:4.1f} s   last: {result.text[:60]}")


asyncio.run(main())
