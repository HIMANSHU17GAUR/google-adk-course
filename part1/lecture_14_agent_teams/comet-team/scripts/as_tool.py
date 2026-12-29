"""One agent asks another one. What does the front desk tell the expert, and what does it tell the customer?"""

import asyncio
import json
import re
import sys

from google.adk.agents import Agent
from google.adk.tools import AgentTool
from pydantic import BaseModel

from agents.comet.team import SMALL
from agents.comet.tools import check_line
from scripts.helper import Talk, nice


class Case(BaseModel):
    """The expert only gets the words of the customer."""
    words_of_the_customer: str


DESK = ("You are the front desk of Comet, an internet company. Ask the expert about every problem with the internet. "
        "Then tell the customer in one or two sentences what to do.")
guessing = Agent(name="expert", model=SMALL, mode="single_turn", description="Knows everything about lines, routers and wifi. Needs all the technical details of the line.",
                 instruction="You help with internet problems. Use the details that you get. Answer in one sentence.")
measuring = Agent(name="expert", model=SMALL, mode="single_turn", description="Measures the line of the customer, and knows what to do.", input_schema=Case, tools=[check_line],
                  instruction="You help with internet problems. Always measure the line first. Only say what you have measured. Answer in one sentence.")


INVENTED = re.compile(r"already|notified|dispatch|crew|working on|on (the|their|its) way|as quickly|shortly|soon", re.I)
GUESS = {
    "an expert without a tool": {"sub_agents": [guessing]},
    "the same, and it may not hand over": {"sub_agents": [guessing.clone(update={"disallow_transfer_to_parent": True, "disallow_transfer_to_peers": True})]},
}
MEASURE = {
    "the expert measures": {"sub_agents": [measuring]},
    "the expert measures, as AgentTool": {"tools": [AgentTool(measuring.clone(update={"mode": None}))]},
    "the expert measures, and answers directly": {"tools": [AgentTool(measuring.clone(update={"mode": None}), skip_summarization=True)]},
}


async def main():
    for name, team in (GUESS if "guess" in sys.argv else MEASURE).items():
        desk = Agent(name="front_desk", model=SMALL, instruction=DESK, **team)
        results = await asyncio.gather(*(Talk(desk, customer="C-1002").say("Nothing works here since this morning! What should I do?") for _ in range(10)))
        cable = sum("street" in answer(result) for result in results)
        invented = sum(bool(INVENTED.search(answer(result))) for result in results)
        stopped = sum(result.text.startswith("STOPPED") for result in results)
        print(f"\n{name}")
        print(f"   {cable} of 10 find the broken cable, {invented} of 10 invent something, {stopped} of 10 stopped")
        print("   what we see:   ", ", ".join(results[0].path)[:92])
        for result in results[:1]:
            asked = next(call.args for event in result.events for call in event.get_function_calls())
            print("   desk to expert:", json.dumps(asked, ensure_ascii=False)[:92])
            print("  ", nice(f"to Tomás:       {answer(result)}")[:200])


def answer(result) -> str:
    """The text for the customer. With skip_summarization, it is the result of the tool."""
    last = result.events[-1].get_function_responses()
    return str(last[0].response.get("result")) if last else result.text


if __name__ == "__main__":
    asyncio.run(main())
