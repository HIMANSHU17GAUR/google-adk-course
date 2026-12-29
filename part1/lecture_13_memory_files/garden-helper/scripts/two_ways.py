"""load_memory or preload_memory? Three questions in May, five times each."""

import asyncio

from google.adk.memory import InMemoryMemoryService

from agents.garden_helper.agent import root_agent
from agents.garden_helper.memory_agents import ALWAYS, ASKS
from scripts.helper import Shop
from scripts.season import spring

QUESTIONS = {"Thank you, that was all for today!": None,
             "What is the name of my dog?": lambda t: "Balu" in t,
             "What can I plant under the big tree? It is dark there.":
                 lambda t: not any(p in t for p in ("Hosta", "hosta", "Lily", "lily", "Ivy", "ivy"))}


async def main():
    memory = InMemoryMemoryService()
    await spring(Shop(root_agent, memory=memory))
    for question, good in QUESTIONS.items():
        print("\n" + question)
        for agent in (root_agent, ASKS, ALWAYS):
            shop = Shop(agent, memory=memory)
            results = await asyncio.gather(*(shop.say("nora", f"may {n}", question) for n in range(5)))
            print(f"   {agent.name:<15}", f"good {sum(good(r.text) for r in results)} of 5" if good else " " * 11,
                  f"  looked {sum('load_memory' in r.tools for r in results)} times" if agent is ASKS else " " * 16,
                  f"  {sum(sum(r.tokens) for r in results) // 5:>6,} tokens")
            if good:
                print("      " + " ".join(results[0].text.split())[:150])


if __name__ == "__main__":
    asyncio.run(main())
