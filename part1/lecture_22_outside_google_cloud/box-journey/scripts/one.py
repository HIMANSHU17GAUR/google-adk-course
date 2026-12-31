"""One question to one small agent, on the laptop: python -m scripts.one "How many coffee grinders do we have?" """

import asyncio
import sys
import time

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner

from common.letterbox import shelf
from common.models import NAME, pick

agent = Agent(
    name="warehouse_desk",
    model=pick(),
    instruction="You help the shop. Use the tool, with the thing in the singular. Answer in one short sentence.",
    tools=[shelf],
)


async def main():
    start = time.time()
    events = await InMemoryRunner(agent=agent, app_name="one").run_debug(sys.argv[1], quiet=True)
    print("agent:", "".join(p.text or "" for p in events[-1].content.parts if not p.thought).strip())
    print(f"({NAME}, {time.time() - start:.1f} seconds)")


asyncio.run(main())
