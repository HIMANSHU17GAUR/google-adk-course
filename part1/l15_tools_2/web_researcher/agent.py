"""A built-in tool: Google Search grounding."""
from google.adk.agents import Agent
from google.adk.tools import google_search

root_agent = Agent(
    name="web_researcher",
    model="gemini-3.5-flash",
    instruction=(
        "Answer with up-to-date facts from Google Search. "
        "Keep it to three short sentences."
    ),
    tools=[google_search],
)
