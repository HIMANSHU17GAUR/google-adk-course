"""The same agent of the shipping team, now with ADK."""

from google.adk.agents.llm_agent import Agent

PARCELS = {'BB-1001': 'in the delivery van', 'BB-1002': 'waiting at customs'}


def track_parcel(number: str) -> str:
    """Returns where a parcel is. The number looks like BB-1001."""
    return PARCELS.get(number, 'unknown parcel number')


root_agent = Agent(
    model='gemini-3.8-flash',
    name='parcel_agent',
    description='Tells customers where their parcel is.',
    instruction='You help customers with their parcel. Answer in one sentence.',
    tools=[track_parcel],
)
