"""The customer may see the notes, correct them, and delete them. And private things need a yes."""

from google.adk.memory.memory_entry import MemoryEntry
from google.adk.tools import FunctionTool, ToolContext, preload_memory
from google.genai import types

from .agent import INSTRUCTION, root_agent


async def my_notes(tool_context: ToolContext) -> dict[str, str]:
    """All notes about this customer, with their numbers."""
    found = await tool_context.search_memory("all")
    return {entry.id: entry.content.parts[0].text for entry in found.memories}


async def delete_note(number: str, tool_context: ToolContext) -> str:
    """Deletes one note. Look at my_notes first, to find the number."""
    await tool_context.delete_memory(number)
    return f"note {number} is deleted"


async def note_health(sentence: str, tool_context: ToolContext) -> str:
    """Writes down something about health, like an allergy, after a yes of the customer. Not for the garden, pets or wishes."""
    await tool_context.add_memory(memories=[MemoryEntry(content=types.ModelContent(sentence))])
    return "saved"


open_helper = root_agent.clone(update={
    "instruction": INSTRUCTION + """
The customer may always see, correct and delete the notes. To correct a note, delete it and write a new one.
Something about health? Call note_health at once, without a question. A button asks the customer for you.
Everything else is written down later, by somebody else. You don't have to do that.
Something about the customer is not in the notes? Then say it, and never guess.""",
    "tools": [*root_agent.tools, preload_memory, my_notes, delete_note, FunctionTool(note_health, require_confirmation=True)]})
