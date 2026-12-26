from google.adk.agents import Agent

root_agent = Agent(
    name="wrong_model",
    model="gemini-3.8-flsh",
    description="An agent with a typing mistake in the name of the model.",
    instruction="Answer in one short sentence.",
)
