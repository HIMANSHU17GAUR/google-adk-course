"""Claude on Google Cloud: only the name changes. But first, somebody must switch it on."""

import asyncio

from agents.help_desk.agent import root_agent
from scripts.helper import ask


async def main():
    agent = root_agent.clone(update={"model": "claude-sonnet-5-6"})
    try:
        print((await ask(agent, "K-104 shows E07. What can I do?")).text)
    except Exception as error:
        print(type(error).__name__, getattr(error, "status_code", ""))
        print(str(error)[:420])


asyncio.run(main())
