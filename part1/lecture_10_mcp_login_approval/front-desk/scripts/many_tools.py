"""Every tool has a price: its description travels to the model, with every question."""

import asyncio

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from scripts.helper import ask


def files(**more) -> McpToolset:
    return McpToolset(connection_params=StdioConnectionParams(timeout=60, server_params=StdioServerParameters(
        command="npx", args=["-y", "@modelcontextprotocol/server-filesystem@2.6.0", "data/letters"])), **more)


async def main():
    for title, toolset in (("no server", None), ("the complete server", files()),
                           ("only two tools", files(tool_filter=["list_directory", "read_text_file"]))):
        tools = await toolset.get_tools() if toolset else []
        agent = Agent(name="front_desk", model="gemini-3.8-flash", tools=[toolset] if toolset else [],
                      instruction="Answer only with the word hello.")
        result = await ask(agent, "Hello")
        print(f"{title:<20} {len(tools):>2} tools  {result.tokens_in:>6,} tokens for one Hello")
        if toolset:
            await toolset.close()


asyncio.run(main())
