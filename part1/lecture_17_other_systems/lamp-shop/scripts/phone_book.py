"""A phone book for agents. Our shop doesn't know any agent by heart. It looks them up when it starts."""

import asyncio
import json
from pathlib import Path

import httpx
from google.adk import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.tools.agent_tool import AgentTool

from agents.lamp_shop.agent import root_agent
from agents.lamp_shop.orders import find_order
from scripts.ask import talk

CARD = "/.well-known/agent-card.json"


def look_up() -> list[RemoteA2aAgent]:
    """Reads the card of each agent. Takes only agents that a person has approved, and that are at home."""
    agents = []
    for entry in json.loads(Path("phone_book.json").read_text()):
        address = entry["address"]
        if not entry["approved_by"]:
            print(f"{address}  nobody has approved this agent: we don't call it")
            continue
        try:
            card = httpx.get(address + CARD, timeout=5).json()
        except httpx.HTTPError:
            print(f"{address}  nobody at home")
            continue
        print(f"{address}  {card['name']}: {card['description']}")
        agents.append(RemoteA2aAgent(name=card["name"], description=card["description"], agent_card=address + CARD, use_legacy=False))
    return agents


if __name__ == "__main__":
    shop = Agent(name="lamp_shop", model=root_agent.model, tools=[find_order, *map(AgentTool, look_up())],
                 instruction="You are the assistant of a small lamp shop. Answer in one or two short sentences. Ask the other agents, and guess nothing.")
    asyncio.run(talk(shop, "Where is my lamp? Order 1001.", "And how much customs is it for a lamp from Japan for 420 euros?"))
