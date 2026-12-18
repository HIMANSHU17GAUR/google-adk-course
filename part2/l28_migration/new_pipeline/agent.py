"""ADK 2.x style: a Workflow, data along the edge."""
from google.adk import Agent, Workflow

writer = Agent(
    name="writer",
    model="gemini-3.1-flash-lite",
    instruction="Write a two-line product note about the "
                "product in the message.",
)

editor = Agent(                 # gets the writer's output
    name="editor",
    model="gemini-3.1-flash-lite",
    instruction="Shorten the text you receive to one line.",
)

root_agent = Workflow(
    name="new_pipeline",
    edges=[("START", writer, editor)],
)
