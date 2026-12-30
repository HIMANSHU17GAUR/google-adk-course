"""The customer wants something else. Does our shop know that Red Fox can do it? It only knows our description.

uv run python -m scripts.follow_up short
"""

import asyncio
import sys

from google.adk import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

from agents.lamp_shop.agent import root_agent
from agents.lamp_shop.orders import find_order
from scripts.ask import talk

DESCRIPTIONS = {
    "short": "The agent of the parcel company. It knows where a parcel is. It needs the number of the parcel.",
    "good": "Red Fox Parcels. It knows where a parcel is, and it tells the driver where to leave it. It needs the number of the parcel.",
    "card": "",                                     # empty: then ADK takes the description from the card
}


def shop(description: str) -> Agent:
    fox = RemoteA2aAgent(name="red_fox", description=description, use_legacy=False, agent_card="http://localhost:8001/.well-known/agent-card.json")
    return Agent(name="lamp_shop", model=root_agent.model, instruction=root_agent.instruction, tools=[find_order], sub_agents=[fox])


if __name__ == "__main__":
    for name in sys.argv[1:] or DESCRIPTIONS:
        print(f"\n--- {name}")
        asyncio.run(talk(shop(DESCRIPTIONS[name]), "Hello! Where is my lamp? Order 1001.", "Can the driver leave it in the garage?"))
