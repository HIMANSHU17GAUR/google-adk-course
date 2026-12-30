"""Red Fox as an MCP server. Any program that speaks MCP can use the whole agent as one tool."""

from dotenv import load_dotenv
from google.adk.tools.mcp_tool import to_mcp_server

load_dotenv()

from agents.red_fox.agent import root_agent  # noqa: E402  (after .env)

if __name__ == "__main__":
    to_mcp_server(root_agent).run()
