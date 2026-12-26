"""The same agent, but one message is never saved twice."""

from pathlib import Path

from google.adk.agents import Agent
from google.adk.tools import ToolContext

DONE = Path("done.log")


def save_task(team: str, urgent: bool, summary: str, tool_context: ToolContext) -> dict:
    """Saves a task for one team: delivery, payment or product."""
    message_id = tool_context.state["trigger_delivery"]["id"]
    if DONE.exists() and message_id in DONE.read_text().split():
        return {"saved": False, "reason": "This message was handled before."}
    line = f"{'URGENT' if urgent else 'normal'} | {team} | {summary}"
    with open("tasks.log", "a") as file:
        file.write(line + "\n")
    with DONE.open("a") as file:
        file.write(message_id + "\n")
    return {"saved": line}


root_agent = Agent(
    name="event_agent_safe",
    model="gemini-3.8-flash",
    instruction=(
        "You get complaints from the system of the shop, as JSON.\n"
        "Read the complaint, and call save_task exactly once.\n"
        "Urgent means: money is missing, or somebody is in danger."
    ),
    tools=[save_task],
)
