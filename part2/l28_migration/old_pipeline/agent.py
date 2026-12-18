"""ADK 1.x style: SequentialAgent, data through state."""
from google.adk.agents import LlmAgent, SequentialAgent

writer = LlmAgent(
    name="writer",
    model="gemini-3.1-flash-lite",
    instruction="Write a two-line product note about: "
                "a steel water bottle.",
    output_key="draft",               # saved to state
)

editor = LlmAgent(
    name="editor",
    model="gemini-3.1-flash-lite",
    instruction="Shorten this to one line: {draft}",
)

root_agent = SequentialAgent(          # deprecated in 2.x
    name="old_pipeline",
    sub_agents=[writer, editor],
)
