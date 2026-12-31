"""One question to the company desk, without a server: python -m scripts.desk "How is the payments service?" """

import asyncio
import sys

from google.adk.runners import InMemoryRunner

from agents.company_desk.agent import root_agent


async def main():
    events = await InMemoryRunner(agent=root_agent, app_name="desk").run_debug(sys.argv[1], quiet=True)
    print("agent:", "".join(p.text or "" for p in events[-1].content.parts if not p.thought).strip())


asyncio.run(main())
