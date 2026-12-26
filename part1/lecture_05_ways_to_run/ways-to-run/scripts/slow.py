"""One slow tool, five customers at the same time."""

import asyncio
import sys
import time

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.agents.run_config import RunConfig, ToolThreadPoolConfig
from google.adk.runners import InMemoryRunner
from google.genai import types


def get_price(product: str) -> dict:
    """Finds the price of a product in the old price system."""
    time.sleep(4)  # the old system is slow
    return {"product": product, "price": "29 EUR"}


load_dotenv()
agent = Agent(
    name="price_agent",
    model="gemini-3.8-flash",
    instruction="Look up each price with get_price. Answer in one short sentence.",
    tools=[get_price],
)
runner = InMemoryRunner(agent=agent)
runner.auto_create_session = True


async def customer(number: int, config: RunConfig):
    start = time.time()
    message = types.Content(role="user", parts=[types.Part(text="Price of a lamp?")])
    async for _ in runner.run_async(
        user_id=f"c{number}", session_id="s1", new_message=message, run_config=config
    ):
        pass
    print(f"customer {number} has the answer after {time.time() - start:4.1f} seconds")


async def main(helpers: int):
    pool = ToolThreadPoolConfig(max_workers=helpers) if helpers else None
    config = RunConfig(tool_thread_pool_config=pool)
    await asyncio.gather(*[customer(n, config) for n in range(1, 6)])


asyncio.run(main(int(sys.argv[1])))
