"""Google Search and our own tool in one agent. An old model, a new model, and two ways out."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools import google_search
from google.adk.tools.google_search_tool import GoogleSearchTool

from scripts.helper import ask

QUESTION = "Is 1 April 2027 a public holiday in Lisbon? And how many days off do I have left?"


def my_days_off() -> dict:
    """Shows how many days off this person has left this year."""
    return {"days_left": 9}


def helper_agent(model: str, tools: list, **more) -> Agent:
    return Agent(name="hr", model=model, tools=tools, **more,
                 instruction="You help the staff of a bakery in Lisbon. Max 30 words.")


searcher = Agent(name="searcher", model="gemini-3.5-flash-lite", tools=[google_search], mode="single_turn",
                 description="Searches the web. Give it one full question.",
                 instruction="Search, and answer in one sentence.")

WAYS = [
    ("1. old model, both tools", helper_agent("gemini-2.5-flash", [google_search, my_days_off])),
    ("2. new model, both tools", helper_agent("gemini-3.8-flash", [google_search, my_days_off])),
    ("3. old model, bypass", helper_agent(
        "gemini-2.5-flash", [GoogleSearchTool(bypass_multi_tools_limit=True), my_days_off])),
    ("4. a searcher as a helper", helper_agent("gemini-3.8-flash", [my_days_off], sub_agents=[searcher])),
]


async def main():
    for name, agent in WAYS:
        print(name)
        try:
            result = await ask(agent, QUESTION)
            print("   calls: ", [call for call, _ in result.calls])
            print("   answer:", result.text.strip().replace("\n", " ")[:150])
        except Exception as error:
            print("   ERROR: ", str(error).split("'message': '")[-1][:98])


if __name__ == "__main__":
    asyncio.run(main())
