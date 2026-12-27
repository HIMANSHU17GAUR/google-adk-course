"""A tool that tells us how far it is. It uses yield, and not only return."""

import asyncio
import time

from google.adk.agents import Agent
from google.adk.events import Event
from google.adk.runners import InMemoryRunner
from google.genai import types


async def search_warehouses(item: str):
    """Searches all warehouses for an item."""
    for number, city in enumerate(("Porto", "Leeds", "Pune"), 1):
        await asyncio.sleep(1.5)
        yield Event(message=f"I have looked in {city}, {number} of 3.")   # for the customer
    yield {"item": item, "best_place": "Leeds", "pieces": 7}            # for the model


agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[search_warehouses],
              instruction="You help customers. Max 20 words.")


async def main():
    runner = InMemoryRunner(agent=agent, app_name="shop")
    session = await runner.session_service.create_session(app_name="shop", user_id="ana")
    start = time.time()
    async for event in runner.run_async(user_id="ana", session_id=session.id,
                                        new_message=types.UserContent("Where is a rain jacket in L?")):
        for part in event.content.parts if event.content else []:
            if part.text:
                print(f"{time.time() - start:4.1f} s  {event.author:18} {part.text.strip()}")
            if part.function_response:
                print(f"{time.time() - start:4.1f} s  {'for the model':18} {part.function_response.response}")


asyncio.run(main())
