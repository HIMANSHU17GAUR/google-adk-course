"""What is in the memory after spring, and which words find it? """

import asyncio

from google.adk.memory import InMemoryMemoryService

from agents.garden_helper.agent import root_agent
from scripts.helper import APP, Shop
from scripts.season import spring


async def main():
    memory = InMemoryMemoryService()
    await spring(Shop(root_agent, memory=memory))
    for query in ["dog", "Balu", "pet", "animals", "poisonous", "What can I plant under the big tree?"]:
        found = (await memory.search_memory(app_name=APP, user_id="nora", query=query)).memories
        print(f"\n{query}: {len(found)} found")
        for entry in found[:4]:
            print(f"   {entry.timestamp[:10]}  {entry.author:<14} {' '.join(entry.content.parts[0].text.split())[:76]}")


if __name__ == "__main__":
    asyncio.run(main())
