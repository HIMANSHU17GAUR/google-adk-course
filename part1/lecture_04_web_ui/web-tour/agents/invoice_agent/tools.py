"""Tools of the invoice assistant."""
from google.adk.tools import ToolContext
from google.genai import types


async def save_note(file_name: str, text: str, tool_context: ToolContext) -> dict:
    """Saves a short note about an invoice as a text file.

    Args:
        file_name: The name of the file, for example "invoice_note.txt".
        text: The text of the note.
    """
    version = await tool_context.save_artifact(
        file_name, types.Part.from_bytes(data=text.encode(), mime_type="text/plain")
    )
    return {"status": "success", "file": file_name, "version": version}
