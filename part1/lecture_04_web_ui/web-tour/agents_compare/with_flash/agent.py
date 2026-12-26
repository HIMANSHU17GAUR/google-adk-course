from google.adk.agents import Agent

root_agent = Agent(
    name="with_flash",
    model="gemini-3.8-flash",
    description="The same agent with another model.",
    instruction="You help the employees of a bank. Calculate carefully. Answer in one or two short sentences.",
)
