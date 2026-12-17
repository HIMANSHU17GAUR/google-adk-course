"""A tiny MCP server that keeps notes in a JSON file."""
import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer

NOTES = Path(__file__).with_name("notes.json")
server = MCPServer("notes")


def _load() -> list:
    if not NOTES.exists():
        return []
    return json.loads(NOTES.read_text())


@server.tool()
def add_note(text: str) -> str:
    """Save a short note."""
    notes = _load() + [text]
    NOTES.write_text(json.dumps(notes, indent=1))
    return f"Saved. You now have {len(notes)} notes."


@server.tool()
def list_notes() -> list[str]:
    """List all saved notes."""
    return _load()


if __name__ == "__main__":
    server.run()  # talks over stdin and stdout
