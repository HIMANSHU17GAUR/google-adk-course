"""Your first agent: a kitchen helper with no tools yet."""
from google.adk.agents import Agent

root_agent = Agent(
    name="chef",
    model="gemini-2.5-flash",
    description="Suggests quick home recipes.",
    instruction=(
        "You are a friendly home chef. "
        "Suggest one simple dish the user can cook "
        "with what they have. "
        "Give the dish name, then at most 5 short steps."
    ),
)
