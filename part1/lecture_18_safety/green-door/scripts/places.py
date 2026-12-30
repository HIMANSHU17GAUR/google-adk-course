"""Six places where our own code can look in: python -m scripts.places"""

import asyncio

from agents.front_desk.agent import root_agent
from scripts.ask import talk


def show(place: str):
    """Makes a callback that only prints its name. Then, everything goes on as usual."""

    def callback(*args, tool=None, **more):
        print(f"            [{place}{': ' + tool.name if tool else ''}]")

    return callback


agent = root_agent.model_copy(
    update={
        name: show(name.removesuffix("_callback").replace("_", " "))
        for name in (
            "before_agent_callback",
            "before_model_callback",
            "after_model_callback",
            "before_tool_callback",
            "after_tool_callback",
            "after_agent_callback",
        )
    }
)

if __name__ == "__main__":
    asyncio.run(talk(agent, "Hello! When is my appointment?"))
