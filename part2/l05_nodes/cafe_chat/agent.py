"""A chat agent can only come straight after START."""
from google.adk import Agent, Workflow


def greet(node_input: str):
    return f"Hello {node_input}"


chatty = Agent(name="chatty", model="gemini-3.5-flash",
               mode="chat",
               instruction="Chat with the customer.")

root_agent = Workflow(
    name="cafe_chat",
    edges=[("START", greet, chatty)],
)
