"""Three checks at the same time. And what happens, if all three write into the same key?"""

import asyncio
import time

from google.adk.agents import Agent, ParallelAgent, SequentialAgent

from agents.comet.team import SMALL
from agents.comet.tools import check_line, my_invoices
from scripts.helper import Talk


def check(name: str, key: str, task: str, *tools) -> Agent:
    return Agent(name=name, model=SMALL, tools=list(tools), output_key=key, instruction=task + " Use your tool. Answer in one short sentence.")


def team(keys: list[str], kind) -> SequentialAgent:
    checks = [check("line", keys[0], "Is the line of the customer okay?", check_line),
              check("bills", keys[1], "Has the customer paid the same month twice?", my_invoices),
              check("wifi", keys[2], "Is the wifi of the customer okay?", check_line)]
    last = Agent(name="report", model=SMALL, include_contents="none",
                 instruction="Write one line for each fact, and nothing else:\n" + "\n".join(f"- {{{key}}}" for key in dict.fromkeys(keys)))
    return SequentialAgent(name="check_up", sub_agents=[kind(name="checks", sub_agents=checks), last])


async def main():
    for title, keys, kind in (("one after the other", ["line", "bills", "wifi"], SequentialAgent),
                              ("at the same time", ["line", "bills", "wifi"], ParallelAgent),
                              ("at the same time, one key for all", ["result"] * 3, ParallelAgent)):
        start = time.perf_counter()
        result = await Talk(team(keys, kind)).say("Please check everything for this customer.")
        print(f"\n{title}: {time.perf_counter() - start:.1f} seconds")
        print(result.events[-1].content.parts[0].text)


if __name__ == "__main__":
    asyncio.run(main())
