"""An agent without a user. It reacts to messages from other systems."""

from google.adk.agents import Agent


def save_task(team: str, urgent: bool, summary: str) -> dict:
    """Saves a task for one team: delivery, payment or product."""
    line = f"{'URGENT' if urgent else 'normal'} | {team} | {summary}"
    with open("tasks.log", "a") as file:
        file.write(line + "\n")
    return {"saved": line}


root_agent = Agent(
    name="event_agent",
    model="gemini-3.8-flash",
    instruction=(
        "You get complaints from the system of the shop, as JSON.\n"
        "Read the complaint, and call save_task exactly once.\n"
        "Urgent means: money is missing, or somebody is in danger."
    ),
    tools=[save_task],
)
