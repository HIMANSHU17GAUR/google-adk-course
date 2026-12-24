"""Two plugins of ADK that write only on this laptop.

Both are for development: they write the words of the guest.
"""

import asyncio
import contextlib
import io
import os
import re
import stat
import tempfile
from pathlib import Path

import desk
from google.adk.plugins import LoggingPlugin
from google.adk.plugins.debug_logging_plugin import (
    DebugLoggingPlugin,
)

desk.model.speed = 20
WORD = "marigold"
QUESTION = f"I am {WORD}. What does a room cost?"


def screen():
    """LoggingPlugin prints. We catch what it prints."""
    paper = io.StringIO()
    with contextlib.redirect_stdout(paper):
        asyncio.run(desk.ask(QUESTION, LoggingPlugin()))
    return paper.getvalue()


def file():
    """DebugLoggingPlugin adds one YAML document to a file."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "adk_debug.yaml"
        plugin = DebugLoggingPlugin(output_path=str(path))
        asyncio.run(desk.ask(QUESTION, plugin))
        mode = stat.S_IMODE(os.stat(path).st_mode)
        return path.read_text(), f"{mode:o}"


def row(name, text):
    lines, letters = len(text.splitlines()), len(text)
    words = "yes" if WORD in text else "no"
    print(f"{name:<20}{lines:>6}{letters:>9,}   {words}")


if __name__ == "__main__":
    print("stand-in model; ONE answer of StayDesk")
    print("plugin               lines  letters   guest's words")
    row("LoggingPlugin", screen())
    text, mode = file()
    row("DebugLoggingPlugin", text)
    print("rights of the debug file:", mode, "(only the owner)")
    kinds = re.findall("entry_type: (.+)", text)
    print("entries in it:", len(kinds))
