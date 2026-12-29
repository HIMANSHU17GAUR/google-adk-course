"""When do we write into the memory? After each answer, or once at the end? We count the work of the notebook."""

import asyncio
import time

from agents.garden_helper.agent import root_agent
from agents.garden_helper.notebook import Notebook
from scripts.helper import APP, Shop

TALK = ["Hello, I am Mateo from Valencia.", "I have a roof garden, it is very windy.", "What can I plant there? It is sunny.",
        "How often do I have to water that?", "In August I am away for three weeks.", "Okay, thank you. Bye!"]


async def main():
    for way in ("after each answer, all pages", "after each answer, only the new pages", "once, at the end"):
        notebook, start, before, slowest = Notebook(":memory:"), time.time(), 0, 0.0
        shop = Shop(root_agent, memory=notebook)
        for sentence in TALK:
            await shop.say("mateo", "talk", sentence)
            session, clock = await shop.session("mateo", "talk"), time.time()
            if "all pages" in way:
                await notebook.add_session_to_memory(session)
            if "new pages" in way:
                await notebook.add_events_to_memory(app_name=APP, user_id="mateo", session_id="talk",
                                                    events=session.events[before:])
            before, slowest = len(session.events), max(slowest, time.time() - clock)
        if "end" in way:
            await notebook.add_session_to_memory(session)
        print(f"\n{way}: {notebook.calls} calls, {notebook.tokens:,} tokens, the customer waits up to {slowest:.1f} seconds more")
        print("   " + "\n   ".join(text for _, _, text, _ in notebook.facts(APP, "mateo")))


if __name__ == "__main__":
    asyncio.run(main())
