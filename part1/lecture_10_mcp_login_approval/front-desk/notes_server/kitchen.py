"""The kitchen has a notebook, too. The tool has the same name as ours."""

from mcp.server import MCPServer

server = MCPServer("kitchen")


@server.tool()
def list_notes() -> list[str]:
    """Shows the notes of the kitchen."""
    return ["table 4: no nuts", "tomorrow: 12 breakfasts"]


if __name__ == "__main__":
    server.run()
