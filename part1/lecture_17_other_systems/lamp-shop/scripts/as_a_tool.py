"""Red Fox again, but over MCP. mcp_server.py = the whole agent is one tool. mcp_tools.py = only the tool, without an agent."""

import asyncio
import os
import sys

from google.adk import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

from agents.lamp_shop.agent import root_agent
from agents.lamp_shop.orders import find_order
from scripts.ask import talk


def red_fox(file: str) -> McpToolset:
    return McpToolset(connection_params=StdioConnectionParams(timeout=60, server_params=StdioServerParameters(
        command="../red-fox/.venv/bin/python", args=[file], cwd="../red-fox", env=dict(os.environ))))


async def main(file: str):
    tools = red_fox(file)
    for tool in await tools.get_tools():
        fields = tool.raw_mcp_tool.input_schema["properties"]
        print(f"the tool   {tool.name}({', '.join(fields)}): {tool.description.splitlines()[0]}")
    shop = Agent(name="lamp_shop", model=root_agent.model, instruction=root_agent.instruction, tools=[find_order, tools])
    await talk(shop, "Hello! Where is my lamp? Order 1001.", show_answers=True)
    await tools.close()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "mcp_server.py"))
