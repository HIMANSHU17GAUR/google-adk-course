"""Three conversations go into our own notebook. What stands in it, and which words find the dog?"""

import asyncio
from pathlib import Path

from agents.garden_helper.agent import root_agent
from agents.garden_helper.notebook import Notebook
from scripts.helper import APP, Shop
from scripts.season import spring


async def main():
    Path("notebook.db").unlink(missing_ok=True)
    memory = Notebook(top=2)                      # a search gives back the two best facts
    await spring(Shop(root_agent, memory=memory))
    print("the notebook after spring:")
    for number, day, text, _ in memory.facts(APP, "nora"):
        print(f"  {number}  {day}  {text}")
    for query in ["pet", "animals", "kids"]:
        found = (await memory.search_memory(app_name=APP, user_id="nora", query=query)).memories
        print(f"\n{query}\n   " + "\n   ".join(entry.content.parts[0].text for entry in found))


if __name__ == "__main__":
    asyncio.run(main())
