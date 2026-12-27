"""The parcel service is slow. A time limit, a kind answer, and a small memory."""

import asyncio
import time

from google.adk.agents import Agent

from scripts.helper import ask

MEMORY: dict[str, tuple[float, dict]] = {}   # parcel -> (when, answer)


async def parcel_service(order_id: str, wait: float) -> dict:
    await asyncio.sleep(wait)                # a computer that belongs to somebody else
    return {"place": "Hub Leeds", "arrives": "2026-12-29"}


async def track_waiting(order_id: str) -> dict:
    """Shows where a parcel is now."""
    return await parcel_service(order_id, wait=20)

async def track_limit(order_id: str) -> dict:
    """Shows where a parcel is now."""
    try:
        async with asyncio.timeout(3):
            return await parcel_service(order_id, wait=20)
    except TimeoutError:
        return {"problem": "The parcel service does not answer at the moment.",
                "help": "Do not try again now. Tell the customer to ask again in one hour."}

async def track_memory(order_id: str) -> dict:
    """Shows where a parcel is now."""
    saved = MEMORY.get(order_id)
    if saved and time.time() - saved[0] < 600:           # not older than ten minutes
        return saved[1] | {"from": "memory"}
    answer = await parcel_service(order_id, wait=2)
    MEMORY[order_id] = (time.time(), answer)
    return answer


async def main():
    for tool, questions in ((track_waiting, 1), (track_limit, 1), (track_memory, 2)):
        agent = Agent(name="shop", model="gemini-3.5-flash-lite", tools=[tool],
                      instruction="You answer customers of an outdoor shop. Max 25 words.")
        for _ in range(questions):
            result = await ask(agent, "Where is my parcel A-1043?")
            print(f"{tool.__name__:14} {result.seconds:5.1f} s  {result.text.strip()[:85]}")


asyncio.run(main())
