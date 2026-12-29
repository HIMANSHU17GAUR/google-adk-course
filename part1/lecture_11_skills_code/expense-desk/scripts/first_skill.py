"""One question, one skill. We watch what the agent opens."""

import asyncio

from agents.expense_desk.first import root_agent
from scripts.helper import ask, short


async def main():
    result = await ask(root_agent, "I land at 11 in the evening. May I take a taxi to the hotel?")
    for call in result.calls:
        print("opens: ", short(call))
    print("agent: ", result.text)


if __name__ == "__main__":
    asyncio.run(main())
