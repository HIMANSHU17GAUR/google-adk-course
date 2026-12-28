"""A small MCP server: the notebook of the front desk. Normal functions, marked as tools."""

import json
from pathlib import Path

from mcp.server import MCPServer

FILE = Path(__file__).parents[1] / "data" / "notes.json"
server = MCPServer("notes", log_level="ERROR")


def read() -> list[dict]:
    return json.loads(FILE.read_text()) if FILE.exists() else []


@server.tool()
def add_note(room: int, text: str) -> str:
    """Writes one note for the team of the front desk.

    Args:
        room: The number of the room, for example 12.
        text: What has to be done, in one short sentence.
    """
    notes = read() + [{"room": room, "text": text}]
    FILE.write_text(json.dumps(notes, indent=1))
    return f"Saved. There are {len(notes)} notes now."


@server.tool()
def list_notes() -> list[dict]:
    """Shows all open notes of the front desk."""
    return read()


if __name__ == "__main__":
    server.run()
