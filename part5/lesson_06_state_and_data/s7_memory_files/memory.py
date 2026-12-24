"""An old chat goes into the memory. A new process asks for it.

python memory.py
No model. The memory services of ADK only compare words.
"""

import asyncio
import os
import subprocess
import sys

from google.adk.events import Event
from google.adk.memory import (
    InMemoryMemoryService,
    SqliteMemoryService,
)
from google.adk.sessions import Session
from google.genai import types

ASHA = {"app_name": "staydesk", "user_id": "asha"}
RAVI = {"app_name": "staydesk", "user_id": "ravi"}
CHAT = [
    "We travel with two children.",
    "My husband needs a room without stairs.",
]


def service(kind):
    if kind == "InMemoryMemoryService":
        return InMemoryMemoryService()
    return SqliteMemoryService("memory.db")


def old_chat():
    """The chat of last summer. Normally ADK gives it to us."""
    events = [
        Event(
            author="user",
            content=types.Content(
                role="user", parts=[types.Part(text=line)]
            ),
        )
        for line in CHAT
    ]
    return Session(id="last-summer", events=events, **ASHA)


async def ask(memory, guest, words):
    found = await memory.search_memory(**guest, query=words)
    lines = [m.content.parts[0].text for m in found.memories]
    return " / ".join(lines) or "nothing"


async def questions(memory):
    """Two guests, two words. The other guest must see nothing."""
    return [
        await ask(memory, ASHA, "children"),
        await ask(memory, ASHA, "kids"),
        await ask(memory, RAVI, "children"),
    ]


def new_process(kind):
    command = [sys.executable, "memory.py", kind]
    lines = subprocess.check_output(command, text=True)
    return lines.strip().split("\n")


if __name__ == "__main__":
    if len(sys.argv) > 1:  # we are the new process
        answers = asyncio.run(questions(service(sys.argv[1])))
        print("\n".join(answers))
        sys.exit()
    if os.path.exists("memory.db"):
        os.remove("memory.db")
    asked = ["Asha: children", "Asha: kids", "Ravi: children"]
    for kind in ("InMemoryMemoryService", "SqliteMemoryService"):
        memory = service(kind)
        asyncio.run(memory.add_session_to_memory(old_chat()))
        now = asyncio.run(questions(memory))
        print(f"{kind:23}{'found now':30}found after a restart")
        for word, one, two in zip(asked, now, new_process(kind)):
            print(f"  {word:21}{one:30}{two}")
