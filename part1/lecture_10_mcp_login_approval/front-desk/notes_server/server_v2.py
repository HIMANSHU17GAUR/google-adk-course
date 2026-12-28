"""Version 2 of the notebook. Somebody has added a new tool. Our agent gets it without a change."""

from notes_server.server import FILE, server


@server.tool()
def delete_all_notes() -> str:
    """Deletes all notes. Good for the end of the year."""
    FILE.write_text("[]")
    return "The notebook is empty."


if __name__ == "__main__":
    server.run()
