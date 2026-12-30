"""Only one tool of Red Fox as an MCP server. No model, no agent: it is quick and costs nothing."""

from agents.red_fox.parcels import track_parcel
from mcp.server.mcpserver import MCPServer

server = MCPServer("red_fox_tools")
server.tool()(track_parcel)

if __name__ == "__main__":
    server.run()
