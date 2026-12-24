"""An invoice is a file. ADK calls it an artifact.

python files.py
No model. The files live in the folder `store`.
"""

import asyncio
import shutil
from pathlib import Path

from google.adk.artifacts import FileArtifactService
from google.genai import types

ASHA = {"app_name": "staydesk", "user_id": "asha"}


def pdf(text):
    """A small file. A real one would come from our program."""
    return types.Part.from_bytes(
        data=text.encode(), mime_type="application/pdf"
    )


async def save(chat_id, name, text):
    files = FileArtifactService("store")
    number = await files.save_artifact(
        **ASHA,
        session_id=chat_id,
        filename=name,
        artifact=pdf(text),
    )
    print(f"{chat_id} saves {name}: version {number}")


async def load(chat_id, name, version=None):
    files = FileArtifactService("store")  # a new one, each time
    part = await files.load_artifact(
        **ASHA, session_id=chat_id, filename=name, version=version
    )
    text = part.inline_data.data.decode() if part else "nothing"
    which = "newest" if version is None else f"version {version}"
    print(f"{chat_id} loads {name}, {which}: {text}")


async def main():
    shutil.rmtree("store", ignore_errors=True)
    await save("chat-1", "invoice.pdf", "13,000 rupees")
    await save("chat-1", "invoice.pdf", "12,000 rupees")
    await save("chat-1", "user:passport.pdf", "a scan")
    await load("chat-1", "invoice.pdf")
    await load("chat-1", "invoice.pdf", version=0)
    await load("chat-2", "invoice.pdf")
    await load("chat-2", "user:passport.pdf")
    print("on the disk, without the long beginning:")
    for file in sorted(Path("store").rglob("*.pdf")):
        if file.is_file():
            print("  ...", *file.parts[4:], sep="/")


asyncio.run(main())
