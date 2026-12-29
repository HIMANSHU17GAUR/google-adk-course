"""A tool brings a list with 2,000 lines. Three ways, and four questions."""

import asyncio
import csv
import io

from google.adk.agents import Agent
from google.adk.artifacts import InMemoryArtifactService
from google.adk.tools import ToolContext
from google.genai import types

from agents.garden_helper.plants import PLANTS
from scripts.helper import Shop

LIST = [{"number": f"GC-{n:04}", "plant": PLANTS[n % 18]["name"], "pot_cm": 9 + n % 7 * 2, "stock": n * 37 % 60,
         "price": round(PLANTS[n % 18]["price"] * (1 + n % 7 / 4), 2)} for n in range(2000)]


def whole_list() -> list[dict]:
    """The whole price list of the shop."""
    return LIST


async def list_as_file(tool_context: ToolContext) -> dict:
    """Saves the whole price list as a file for the customer."""
    text = io.StringIO()
    writer = csv.DictWriter(text, LIST[0])
    writer.writeheader()
    writer.writerows(LIST)
    await tool_context.save_artifact("prices.csv", types.Part.from_bytes(data=text.getvalue().encode(), mime_type="text/csv"))
    return {"file": "prices.csv", "lines": len(LIST), "first_lines": LIST[:3]}


def search_list(plant: str, highest_price: float) -> dict:
    """Finds articles in stock. The cheapest ones come first."""
    found = [a for a in LIST if plant.lower() in a["plant"].lower() and a["stock"] and a["price"] <= highest_price]
    return {"found": len(found), "cheapest": sorted(found, key=lambda article: article["price"])[:5]}


QUESTIONS = ["Do you have lavender for less than 5 euros? I need the article number.", "Thank you!",
             "And a fern below 12 euros?", "Can I have the whole price list, please?"]


async def main():
    for name, tools in (("the whole list", [whole_list]), ("a search, and the list as a file", [search_list, list_as_file])):
        agent = Agent(name="prices", model="gemini-3.8-flash", tools=tools,
                      instruction="You answer questions about the prices of a garden shop, in one or two short sentences.")
        shop, total = Shop(agent, files=InMemoryArtifactService()), 0
        print("\n" + name)
        for question in QUESTIONS:
            result = await shop.say("nora", "prices", question)
            total += sum(result.tokens)
            print(f"   {sum(result.tokens):>9,} tokens  {question[:40]:<41} {' '.join(result.text.split())[:48]}")
        print(f"   {total:>9,} tokens together")


if __name__ == "__main__":
    asyncio.run(main())
