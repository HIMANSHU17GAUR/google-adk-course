"""The first version: an agent, and one skill."""

from pathlib import Path

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

SKILLS = Path(__file__).parents[2] / "skills"

policy = load_skill_from_dir(SKILLS / "travel-policy")

root_agent = Agent(
    name="expense_desk",
    model="gemini-3.8-flash",
    instruction="You help the people of Paper Boat with their expenses. Answer in at most three short sentences.",
    tools=[SkillToolset(skills=[policy])],
)
