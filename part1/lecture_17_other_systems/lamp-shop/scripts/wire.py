"""What leaves our shop? A small spy prints everything that goes to Red Fox: uv run python -m scripts.wire handover"""

import asyncio
import re
import sys

from google.adk import Agent
from google.adk.a2a.agent.config import A2aRemoteAgentConfig, RequestInterceptor
from google.adk.a2a.converters.part_converter import convert_genai_part_to_a2a_part
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.tools.agent_tool import AgentTool
from google.genai import types

from agents.lamp_shop.agent import root_agent
from agents.lamp_shop.orders import find_order
from scripts.ask import talk


async def spy(context, message, parameters):
    """Runs before each request. It could also change the message, or stop it."""
    for line in "\n".join(part.text or "" for part in message.parts).splitlines():
        if "QUOTED_AGENT_CONTENT" not in line:             # the frame that ADK puts around quotes
            print(f"   TO RED FOX: {line}")
    return message, parameters


def only_the_number(context, *_):
    """Our own code decides what goes out. It finds the last number of a parcel, and sends nothing else."""
    text = " ".join(str(event.content) for event in context.session.events)
    question = f"Where is parcel {re.findall(r'RF-[0-9]+', text)[-1]}?"
    return [convert_genai_part_to_a2a_part(types.Part(text=question))], None


def red_fox(**more):
    return RemoteA2aAgent(
        name="red_fox", use_legacy=False, agent_card="http://localhost:8001/.well-known/agent-card.json",
        description="The agent of the parcel company. It knows where a parcel is. It needs the number of the parcel.",
        config=A2aRemoteAgentConfig(request_interceptors=[RequestInterceptor(before_request=spy)]), **more)


def shop(**more):
    return Agent(name="lamp_shop", model=root_agent.model, instruction=root_agent.instruction, **more)


WAYS = {
    "handover": lambda: shop(tools=[find_order], sub_agents=[red_fox()]),
    "tool": lambda: shop(tools=[find_order, AgentTool(red_fox())]),
    "own_choice": lambda: shop(tools=[find_order], sub_agents=[red_fox(context_builder=only_the_number)]),
}

if __name__ == "__main__":
    for way in sys.argv[1:] or WAYS:
        print(f"\n--- {way}")
        asyncio.run(talk(WAYS[way](), "Hello, this is Ida. I'm in hospital until Friday. Where is my lamp? Order 1001."))
