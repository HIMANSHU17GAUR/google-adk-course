"""One short function: connects an agent with one of our small servers."""

import sys

from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters


def server(module: str, seconds: float = 30, **more) -> McpToolset:
    return McpToolset(connection_params=StdioConnectionParams(timeout=seconds, server_params=StdioServerParameters(
        command=sys.executable, args=["-m", module])), **more)
