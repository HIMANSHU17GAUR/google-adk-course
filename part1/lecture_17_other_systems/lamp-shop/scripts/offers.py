"""Which parcel company? All of them make an offer, and code takes the best one: uv run python -m scripts.offers together"""

import asyncio
import json
import logging
import sys
import time
import warnings

from google.adk import Event, Workflow
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.apps import App
from google.adk.runners import InMemoryRunner
from google.adk.workflow import JoinNode
from google.genai import types

warnings.filterwarnings("ignore")
logging.disable(logging.ERROR)                              # we print our own, short messages
AT_MOST = 5                                                 # days that our customer is willing to wait


def company(name: str, port: int) -> RemoteA2aAgent:
    return RemoteA2aAgent(name=name, use_legacy=False, timeout=5, agent_card=f"http://localhost:{port}/.well-known/agent-card.json")


COMPANIES = (company("red_fox", 8011), company("blue_whale", 8012), company("green_snail", 8013), company("old_horse", 8014))


def choose(ctx):
    """The cheapest company that is quick enough. No answer, no order."""
    offers = {}
    for event in ctx.session.events:
        if event.author in [one.name for one in COMPANIES] and event.content:
            offers[event.author] = json.loads(event.content.parts[0].text)
    good = [name for name, offer in offers.items() if offer.get("days", 99) <= AT_MOST]
    if not good:
        return Event(message="Nobody can do it. A person has to look at it.")
    best = min(good, key=lambda name: offers[name]["price"])
    return Event(message=f"We take {best}: {offers[best]['price']:.2f} euros. Days: {offers[best]['days']}")


WAYS = {
    "one_by_one": [("START", *COMPANIES, choose)],
    "together": [("START", COMPANIES, JoinNode(name="everybody_is_back"), choose)],
}


async def main(way: str):
    runner = InMemoryRunner(app=App(name="offers", root_agent=Workflow(name="offers", edges=WAYS[way])))
    await runner.session_service.create_session(app_name="offers", user_id="nils", session_id="one")
    start, seen = time.time(), set()
    question = types.UserContent("One lamp, 2.5 kilos. What does it cost, and how many days does it take?")
    async for event in runner.run_async(user_id="nils", session_id="one", new_message=question):
        text = "no answer" if event.error_message else event.content.parts[0].text if event.content else ""
        if text and event.author not in seen:
            seen.add(event.author)
            print(f"{time.time() - start:4.1f} s   {event.author:<12} {text}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "together"))
