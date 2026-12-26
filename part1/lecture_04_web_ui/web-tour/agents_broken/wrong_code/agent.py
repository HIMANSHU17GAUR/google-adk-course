from google.adk.agents import Agent

root_agent = Agent(
    name="wrong_code",
    model="gemini-3.8-flash",
    description="An agent with a missing comma.",
    instruction="Answer in one short sentence."
    tools=[],
)
