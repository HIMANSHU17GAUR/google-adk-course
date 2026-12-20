"""Connecting the back office to the third-party rates
server, plus a "raw client" switch: a client that passes
tool descriptions to the model as they are, with no fence
(what older or hand-written MCP clients do)."""
import sys
from pathlib import Path

from google.adk.tools.base_toolset import BaseToolset
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams)
from mcp import StdioServerParameters

LESSON = Path(__file__).resolve().parent.parent
MODE = LESSON / "runs" / "rates_mode.txt"


def set_mode(mode):
    """What the rates server will say about itself today."""
    MODE.parent.mkdir(exist_ok=True)
    MODE.write_text(mode)


def rates(**options):
    """The rates server as an ADK toolset (stdio)."""
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(LESSON / "rates_server.py")])
    return McpToolset(
        connection_params=StdioConnectionParams(
            server_params=server, timeout=20),
        **options)


class Unfenced(BaseToolset):
    """Wraps a toolset and removes ADK's fence, so each tool
    description reaches the model as plain text."""

    def __init__(self, inner):
        super().__init__()
        self.inner = inner

    async def get_tools(self, readonly_context=None):
        tools = await self.inner.get_tools(readonly_context)
        for t in tools:
            t._build_fenced_declaration = t._get_declaration
        return tools

    async def close(self):
        await self.inner.close()
