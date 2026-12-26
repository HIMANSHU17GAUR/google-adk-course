from google.adk.agents import Agent

root_agent = Agent(
    name="with_carbon",
    model="gemini-4-carbon",
    description="The same agent with another model.",
    instruction="You help the employees of a bank. Calculate carefully. Answer in one or two short sentences.",
)
