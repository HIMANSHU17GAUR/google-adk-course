"""Before the agent, and after a tool: python -m scripts.helpers login | long | short"""

import asyncio
import sys

from google.genai import types

from agents.front_desk.agent import root_agent
from scripts.ask import talk


def only_with_login(callback_context):
    """Before the agent: may this person use it at all? If not, a fixed answer."""
    if not callback_context.state.get("patient"):
        return types.ModelContent("Please log in first. Then I can help you.")


def all_my_visits() -> list[dict]:
    """Shows all visits of the patient."""
    return [
        {
            "day": f"{day:02d}.{month:02d}.{year}",
            "doctor": "Dr. Lind",
            "room": 1 + day % 3,
            "note": "normal visit, everything fine",
        }
        for year in range(2026, 2006, -1)
        for month in range(11, 0, -2)
        for day in (17,)
    ]


def only_the_newest(tool, args, tool_context, tool_response):
    """After the tool: the model doesn't need twenty years."""
    if tool.name == "all_my_visits":
        return {"newest visits": tool_response[:3], "how many": len(tool_response)}


async def main(way: str):
    if way == "login":
        agent = root_agent.model_copy(update={"before_agent_callback": only_with_login})
        return await talk(agent, "Hello! When is my appointment?", patient="")
    agent = root_agent.model_copy(
        update={
            "tools": [all_my_visits],
            "after_tool_callback": only_the_newest if way == "short" else None,
        }
    )
    events = await talk(agent, "When was my last visit?")
    print(
        "            tokens:",
        sum(
            event.usage_metadata.total_token_count
            for event in events
            if event.usage_metadata
        ),
    )


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "login"))
