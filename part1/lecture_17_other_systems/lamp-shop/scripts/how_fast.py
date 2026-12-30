"""The same question, three ways to the answer. How long does it take? uv run python -m scripts.how_fast"""

import asyncio
import statistics
import time

from google.adk import Agent
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.adk.tools.agent_tool import AgentTool
from google.genai import types

from agents.lamp_shop.agent import red_fox, root_agent
from scripts.as_a_tool import red_fox as over_mcp


def track_parcel(parcel: str) -> dict:
    """Shows where a parcel is."""
    return {"status": "on the van", "stops_before_you": 9, "arrives": "today, between 2 and 4"}


async def one_question(tool) -> tuple[float, int, int]:
    shop = Agent(name="lamp_shop", model=root_agent.model, tools=[tool], instruction="Answer in one short sentence. Always look it up.")
    runner = InMemoryRunner(app=App(name="shop", root_agent=shop))
    await runner.session_service.create_session(app_name="shop", user_id="ida", session_id="chat")
    start, calls, tokens = time.time(), 0, 0
    async for event in runner.run_async(user_id="ida", session_id="chat", new_message=types.UserContent("Where is parcel RF-4471?")):
        if event.usage_metadata and not event.partial:
            calls, tokens = calls + 1, tokens + event.usage_metadata.total_token_count
    return time.time() - start, calls, tokens


async def main(times=5):
    mcp = over_mcp("mcp_tools.py")
    print("way                      shortest   middle   longest   our calls to the model   our tokens")
    for name, tool in {"a function in our code": track_parcel, "a tool over MCP": mcp, "an agent over A2A": AgentTool(red_fox.model_copy(update={"parent_agent": None}))}.items():
        await one_question(tool)                            # the first call opens the line. We don't count it
        results = [await one_question(tool) for _ in range(times)]
        seconds = [result[0] for result in results]
        print(f"{name:<24} {min(seconds):6.1f} s {statistics.median(seconds):6.1f} s {max(seconds):7.1f} s {results[0][1]:>16} {results[0][2]:>20}")
    await mcp.close()


if __name__ == "__main__":
    asyncio.run(main())
