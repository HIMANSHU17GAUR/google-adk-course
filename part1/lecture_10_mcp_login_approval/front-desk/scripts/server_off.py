"""The server is switched off. What does the agent do? And how do we notice it early?"""

import asyncio
import logging

from scripts.helper import ask
from scripts.per_person import agent, personal


class Short(logging.Formatter):
    def format(self, record):
        return f"the log says:       {record.levelname} {record.getMessage()[:96]}"


async def main():
    logging.disable(logging.WARNING)              # errors are allowed now
    screen = logging.StreamHandler()
    screen.setFormatter(Short())
    logging.getLogger("google_adk").addHandler(screen)
    result = await ask(agent, "What are my notes?", user="mia")
    print("the agent says:    ", result.text.strip())
    try:
        await personal.get_tools()
    except ConnectionError:
        print("our check at start: the notes server is off, please start it first")


asyncio.run(main())
