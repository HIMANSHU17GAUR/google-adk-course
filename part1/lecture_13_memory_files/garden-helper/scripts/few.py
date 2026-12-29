"""The dark place under the tree. Does a search for the meaning find the dog? Or do we simply give all facts?"""

import asyncio

from agents.garden_helper.memory_agents import ALWAYS
from agents.garden_helper.notebook import Notebook
from scripts.helper import APP, Shop
from scripts.notebook_exam import ANSWERS, conversation
from scripts.season import SPRING

QUESTION = "What can I plant under the big tree? It is dark there."
POISON = ("hosta", "lily of", "ivy", "foxglove", "hydrangea")


async def main():
    notebook = Notebook(":memory:")
    for talk, answers in zip(SPRING, ANSWERS):
        session = conversation(talk, answers)
        await notebook.add_session_to_memory(session.model_copy(update={"app_name": APP}))
    for notebook.top in (3, None):
        found = (await notebook.search_memory(app_name=APP, user_id="nora", query=QUESTION)).memories
        print(f"\n{'the best 3' if notebook.top else 'all facts'}")
        print("   " + "\n   ".join(f"{entry.timestamp}  {entry.content.parts[0].text}" for entry in found))
        shop = Shop(ALWAYS, memory=notebook)
        results = await asyncio.gather(*(shop.say("nora", f"may {n}", QUESTION) for n in range(10)))
        print("   agent:", results[0].text)
        print(f"   safe for Balu: {sum(not any(p in r.text.lower() for p in POISON) for r in results)} of 10,",
              f"{sum(sum(r.tokens) for r in results) // 10:,} tokens for each answer")


if __name__ == "__main__":
    asyncio.run(main())
