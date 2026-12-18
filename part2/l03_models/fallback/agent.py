"""An agent that keeps working when its first model fails."""
from google.adk import Agent
from google.adk.models import FallbackModel

root_agent = Agent(
    name="fallback",
    model=FallbackModel(models=[
        "gemini-4-hydrogen",  # first choice
        "gemini-3.5-flash",   # backup on 429 / 5xx errors
    ]),
    instruction="Answer in one short sentence.",
)
