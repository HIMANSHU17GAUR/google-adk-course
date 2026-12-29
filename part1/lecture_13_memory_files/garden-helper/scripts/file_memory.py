"""The memory in a file. Start it twice: the first time it writes, the second time it only searches."""

import asyncio
from pathlib import Path

from google.adk.memory import SqliteMemoryService

from scripts.helper import APP
from scripts.notebook_exam import ANSWERS, conversation
from scripts.season import SPRING


async def main():
    first, memory = not Path("memory.db").exists(), SqliteMemoryService("memory.db")
    if first:
        for talk, answers in zip(SPRING, ANSWERS):
            await memory.add_session_to_memory(conversation(talk, answers).model_copy(update={"app_name": APP}))
        print("written")
    for query in ("dog", "pet", "dogs"):
        found = (await memory.search_memory(app_name=APP, user_id="nora", query=query)).memories
        print(f"{query}: {len(found)} found", *(f"\n   {m.author:<7} {m.content.parts[0].text[:86]}" for m in found))


if __name__ == "__main__":
    asyncio.run(main())
