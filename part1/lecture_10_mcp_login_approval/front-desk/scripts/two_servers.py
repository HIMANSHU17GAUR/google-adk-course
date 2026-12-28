"""Two servers have a tool with the same name. What happens then?"""

import asyncio

from google.adk.agents import Agent

from scripts.connect import server
from scripts.helper import ask, names


async def main():
    for title, a, b in (("no prefix", {}, {}),
                        ("with a prefix", {"tool_name_prefix": "hotel"}, {"tool_name_prefix": "kitchen"})):
        one, two = server("notes_server.server", **a), server("notes_server.kitchen", **b)
        print(f"\n{title}: {[t.name for s in (one, two) for t in await s.get_tools_with_prefix()]}")
        agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[one, two],
                      instruction="You help the front desk of a small hotel. One short sentence.")
        try:
            result = await ask(agent, "What is written in the notebook of the kitchen?")
            print("calls:", names(result.calls), "\nagent:", result.text.strip())
        except Exception as error:
            print(type(error).__name__, str(error)[:300])
        await one.close()
        await two.close()


asyncio.run(main())
