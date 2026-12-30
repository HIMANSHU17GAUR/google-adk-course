"""Two plugins that come with ADK: python -m scripts.ready nothing | retry | logging"""

import asyncio
import sys

from google.adk import Agent
from google.adk.plugins import ReflectAndRetryToolPlugin
from google.adk.plugins.logging_plugin import LoggingPlugin

from scripts.ask import talk


def free_times(day: str) -> list[str]:
    """Shows the free times on a day."""
    if len(day) != 10 or day[4] != "-":
        raise ValueError(
            f"I don't understand the day {day!r}. Please write it so: 2027-01-14."
        )
    return ["9:15", "10:45"]


agent = Agent(
    name="front_desk",
    model="gemini-3.5-flash-lite",
    tools=[free_times],
    instruction="You are the front desk of a doctor's practice. "
    "Today is Monday, 11 January 2027. Always take the day exactly as the patient says it.",
)
WAYS = {
    "nothing": [],
    "retry": [ReflectAndRetryToolPlugin(max_retries=2)],
    "logging": [LoggingPlugin()],
}


async def main(way: str):
    try:
        day = "2027-01-14" if way == "logging" else "14/01/27"
        await talk(agent, f"Is there a free time on {day}?", plugins=WAYS[way])
    except Exception as error:
        print(f"\nThe whole conversation has stopped: {type(error).__name__}: {error}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "nothing"))
