"""The expense desk: skills for the know how, a closed room for code, and tools for the money."""

from pathlib import Path

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.skills import load_skills_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from .claims import save_draft, send_claim
from .room import code_room

SKILLS = Path(__file__).parents[2] / "skills"

INSTRUCTION = """You are the expense desk of Paper Boat, a small design studio in Porto.
Use your skills for every question about money, trips, and rules. Never answer such a question from memory.
Answer in short and friendly sentences."""


async def who_is_it(callback_context: CallbackContext):
    callback_context.state.setdefault("name", "Sam")     # in real life, this comes from the login


root_agent = Agent(
    name="expense_desk",
    model="gemini-3.8-flash",
    instruction=INSTRUCTION,
    before_agent_callback=who_is_it,
    tools=[SkillToolset(skills=load_skills_from_dir(SKILLS), code_executor=code_room(),
                        additional_tools=[save_draft, send_claim])],
)
