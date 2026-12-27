"""300 orders, and one question: how many are late? Three ways to answer it."""

import asyncio

from google.adk.agents import Agent

from scripts.helper import ask

CITIES = ["Porto", "Leeds", "Pune", "Lyon", "Bonn"]
ORDERS = [{"id": f"A-{2000 + n}", "city": CITIES[n % 5], "days_late": n % 9 if n % 7 == 0 else 0}
          for n in range(300)]


def list_orders() -> dict:
    """Lists all open orders with their city and their days of delay."""
    return {"orders": ORDERS}

def list_page(page: int) -> dict:
    """Lists open orders with city and days of delay, 50 on each page. The first page is 1."""
    return {"page": page, "pages": 6, "orders": ORDERS[(page - 1) * 50:page * 50]}

def find_late_orders(city: str = "all", show: int = 3) -> dict:
    """Finds the late orders. Gives the number of all of them, and shows the worst ones.

    Args:
        city: Only this city. Leave it out for all cities.
        show: How many orders to show, at most 10.
    """
    late = [o for o in ORDERS if o["days_late"] and city in ("all", o["city"])]
    worst = sorted(late, key=lambda o: -o["days_late"])[:min(show, 10)]
    return {"late_orders": len(late), "worst": worst}


async def main():
    print("right answer:", sum(o["days_late"] > 0 for o in ORDERS))
    for tool in (list_orders, list_page, find_late_orders):
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[tool],
                      instruction="You help the people in our shop. Max 15 words.")
        result = await ask(agent, "How many orders are late?")
        print(f"{tool.__name__:17} {len(result.calls)} calls  {result.tokens_in:6} tokens  "
              f"{result.seconds:4.1f} s  {result.text.strip()[:60]}")


asyncio.run(main())
