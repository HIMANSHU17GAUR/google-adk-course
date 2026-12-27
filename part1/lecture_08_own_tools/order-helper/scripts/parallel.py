"""Three warehouses, two seconds each. How long does the customer wait?"""

import asyncio
import time

from google.adk.agents import Agent, RunConfig
from google.adk.agents.run_config import ToolThreadPoolConfig

from scripts.helper import ask


def stock_normal(city: str) -> dict:
    """Shows how many rain jackets a warehouse has. One city for each call."""
    time.sleep(2)  # the slow computer of the warehouse
    return {"city": city, "pieces": len(city)}

async def stock_async(city: str) -> dict:
    """Shows how many rain jackets a warehouse has. One city for each call."""
    await asyncio.sleep(2)  # the same slow computer, but we do not block the others
    return {"city": city, "pieces": len(city)}

async def stock_fake_async(city: str) -> dict:
    """Shows how many rain jackets a warehouse has. One city for each call."""
    time.sleep(2)  # async in the name, but it still blocks
    return {"city": city, "pieces": len(city)}


async def test(name, tool, config=None):
    marks = {}

    def before(tool, args, tool_context):
        marks.setdefault("start", time.time())

    def after(tool, args, tool_context, tool_response):
        marks["end"] = time.time()

    agent = Agent(name="shop", model="gemini-3.8-flash", tools=[tool],
                  instruction="Ask all warehouses at the same time. Max 20 words.",
                  before_tool_callback=before, after_tool_callback=after)
    result = await ask(agent, "How many rain jackets are in Porto, Leeds and Pune?", config=config)
    print(f"{name:26} {len(result.calls)} calls   tools {marks['end'] - marks['start']:4.1f} s"
          f"   everything {result.seconds:4.1f} s")


async def main():
    await test("normal function", stock_normal)
    await test("async function", stock_async)
    await test("async, but it blocks", stock_fake_async)
    await test("normal function + threads", stock_normal,
               RunConfig(tool_thread_pool_config=ToolThreadPoolConfig(max_workers=4)))


asyncio.run(main())
