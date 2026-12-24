"""The connection to the toolbox. It is the same for every agent."""

import os

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool import StreamableHTTPConnectionParams

URL = os.environ.get("TOOLBOX_URL", "http://127.0.0.1:8080/mcp")


def toolbox(*names: str) -> McpToolset:
    """Opens the toolbox. With names, the agent sees only these."""
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=URL),
        tool_filter=list(names) or None,
    )
