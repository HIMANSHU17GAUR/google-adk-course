"""One year with Nora, in one minute. The finished helper, with all three cabinets."""

import asyncio
import shutil
from pathlib import Path

from google.adk.artifacts import FileArtifactService
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from agents.garden_helper.notebook import Notebook
from agents.garden_helper.shop import GardenShop
from scripts import helper  # noqa: F401  (a quiet terminal)

LEAF = types.Part(inline_data=types.Blob(data=Path("data/photos/tomato.jpg").read_bytes(), mime_type="image/jpeg", display_name="leaf.jpg"))


async def main():
    shutil.rmtree("files", ignore_errors=True)
    for name in ("year.db", "notes.db"):
        Path(name).unlink(missing_ok=True)
    shop = GardenShop(SqliteSessionService("year.db"), Notebook("notes.db"), FileArtifactService("files"))
    for talk, sentence, *photos in [
            ("march", "I am Nora. We have a dog, Balu, and he eats every plant. And I only want organic things."),
            ("march", "Please draw a plan: sunflowers at the terrace, strawberries at the fence."),
            ("july", "Hello, Nora here. What is wrong with my tomato?", LEAF),
            ("october", "It's Nora. What can I plant under the big tree? It is dark there."),
            ("october", "Who are you talking to, and what do you know about me?")]:
        print(f"\n{talk:<8} Nora:  {sentence}\n         agent: {await shop.answer('nora', talk, sentence, *photos)}")
        await shop.goodbye("nora", talk)
        await asyncio.gather(*shop.work)                        # only for this program: next month comes very soon
    print("\nPlease delete everything about me.", await shop.forget("nora"))
    print("january  agent:", await shop.answer("nora", "january", "Hello, it's Nora. What is the name of my dog?"))


if __name__ == "__main__":
    asyncio.run(main())
