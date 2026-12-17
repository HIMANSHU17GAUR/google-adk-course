"""An agent that uses tools from an MCP server."""
import sys
from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams)
from mcp import StdioServerParameters

SERVER = Path(__file__).with_name("notes_server.py")

root_agent = Agent(
    name="notes_mcp",
    model="gemini-2.5-flash",
    instruction="Help the user keep short notes.",
    tools=[McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command=sys.executable, args=[str(SERVER)]),
        ),
    )],
)
