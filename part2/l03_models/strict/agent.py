"""Same idea, but the first model is not allowed for us."""
from google.adk import Agent
from google.adk.models import FallbackModel

root_agent = Agent(
    name="strict",
    model=FallbackModel(models=[
        "gemini-4-neon",      # 403: no access in this project
        "gemini-3.5-flash",
    ]),
    instruction="Answer in one short sentence.",
)
