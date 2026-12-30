"""An agent from another world: written in JavaScript, without ADK, and without a model."""

import asyncio

from google.adk import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.tools.agent_tool import AgentTool

from agents.lamp_shop.agent import root_agent
from scripts.ask import talk

customs = RemoteA2aAgent(
    name="customs_office",
    agent_card="http://localhost:8002/.well-known/agent-card.json",
    description="Knows how much customs you pay. Needs the thing, its price in euros, and the country.",
    use_legacy=False,
)
shop = Agent(
    name="lamp_shop",
    model=root_agent.model,
    instruction="You are the assistant of a small lamp shop. Answer in one or two short sentences. For customs, always ask customs_office. Never guess a number.",
    tools=[AgentTool(customs)],
)

if __name__ == "__main__":
    asyncio.run(talk(shop, "I'd like to order a paper lamp from Japan for 48 euros. Do I have to pay customs?", "And the big one for 420 euros?"))
