"""Red Fox doesn't answer, answers too late, or doesn't let us in: uv run python -m scripts.trouble offline"""

import asyncio
import os
import sys
import time

from fastapi.openapi.models import APIKey, APIKeyIn
from google.adk import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.auth.auth_credential import AuthCredential, AuthCredentialTypes
from google.adk.tools.agent_tool import AgentTool

from agents.lamp_shop.agent import root_agent
from agents.lamp_shop.orders import find_order
from scripts.ask import talk

RULE = """
    If red_fox gives you an error, say honestly that you can't see at the moment where the parcel is. Guess nothing, and promise nothing."""


def shop(port: int, rule="", **more):
    fox = RemoteA2aAgent(name="red_fox", use_legacy=False, agent_card=f"http://localhost:{port}/.well-known/agent-card.json", **more,
                         description="Red Fox Parcels. It knows where a parcel is. Needs the number of the parcel.")
    return Agent(name="lamp_shop", model=root_agent.model, instruction=root_agent.instruction + rule, tools=[find_order, AgentTool(fox)])


KEY = dict(auth_scheme=APIKey(**{"in": APIKeyIn.header, "name": "X-Partner-Key"}),
           auth_credential=AuthCredential(auth_type=AuthCredentialTypes.API_KEY, api_key=os.getenv("RED_FOX_KEY", "only-for-this-lesson")))
CASES = {
    "offline": lambda: shop(8009),
    "offline_with_rule": lambda: shop(8009, RULE),
    "too_late": lambda: shop(8001, RULE, timeout=0.5),
    "no_key": lambda: shop(8003, RULE),
    "key": lambda: shop(8003, RULE, **KEY),
}

if __name__ == "__main__":
    for case in sys.argv[1:] or CASES:
        print(f"\n--- {case}")
        start = time.time()
        asyncio.run(talk(CASES[case](), "Hello! Where is my lamp? Order 1001."))
        print(f"           after {time.time() - start:.1f} seconds")
