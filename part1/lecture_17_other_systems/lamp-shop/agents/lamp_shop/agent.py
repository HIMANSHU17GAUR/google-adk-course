"""The assistant of the lamp shop. It asks the agent of the parcel company, when a customer looks for a parcel."""

from google.adk import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

from .orders import find_order

red_fox = RemoteA2aAgent(
    name="red_fox",
    description="The agent of the parcel company. It knows where a parcel is. It needs the number of the parcel.",
    agent_card="http://localhost:8001/.well-known/agent-card.json",
    use_legacy=False,
)

root_agent = Agent(
    name="lamp_shop",
    model="gemini-3.5-flash-lite",
    instruction="""You are the assistant of a small lamp shop. Be friendly, and answer in one or two short sentences.
    First look up the order. If the customer wants to know where the parcel is, ask red_fox.""",
    tools=[find_order],
    sub_agents=[red_fox],
)
