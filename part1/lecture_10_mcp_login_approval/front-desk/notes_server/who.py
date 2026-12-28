"""A server for many people. It looks into the header, and it shows only the notes of this person."""

import uvicorn
from mcp.server import MCPServer
from mcp.server.mcpserver import Context

server = MCPServer("personal notes")
NOTES = {"leo": ["call the plumber"], "mia": ["buy soap", "room 5 first"]}


@server.tool()
def my_notes(ctx: Context) -> list[str]:
    """Shows the notes of the person who asks."""
    person = ctx.request_context.request.headers.get("x-person", "nobody")
    return NOTES.get(person, [])


if __name__ == "__main__":
    uvicorn.run(server.streamable_http_app(), port=8904, log_level="warning")
