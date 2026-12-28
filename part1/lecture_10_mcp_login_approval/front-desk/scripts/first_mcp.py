"""An agent and a notebook. The notebook is another program, and both speak MCP."""

import asyncio
import sys

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from scripts.helper import ask

notebook = McpToolset(connection_params=StdioConnectionParams(
    server_params=StdioServerParameters(
        command=sys.executable, args=["-m", "notes_server.server"])))

agent = Agent(
    name="front_desk", model="gemini-3.8-flash", tools=[notebook],
    instruction="You help the front desk of a small hotel. Answer in one short sentence.")


async def main():
    for question in ("Room 12 needs a second pillow. Please write it down.",
                     "And the lamp in room 7 is broken.",
                     "What is still open?"):
        result = await ask(agent, question)
        print(f"\nLeo:   {question}")
        for call in result.calls:
            print(f"model: {call.name} {dict(call.args)}")
        print(f"agent: {result.text.strip()}")
    await notebook.close()


asyncio.run(main())
