"""SequentialAgent: writer, then editor, in a fixed order."""
from google.adk.agents import Agent, SequentialAgent

writer = Agent(
    name="writer",
    model="gemini-3.5-flash",
    instruction="Write a 60-word blog intro on the topic.",
    output_key="draft",
)

editor = Agent(
    name="editor",
    model="gemini-3.5-flash",
    instruction=(
        "Edit this draft: shorter sentences, no jargon, "
        "keep it under 50 words.\nDraft: {draft}"
    ),
    output_key="final_post",
)

root_agent = SequentialAgent(
    name="blog_pipeline",
    sub_agents=[writer, editor],
)
