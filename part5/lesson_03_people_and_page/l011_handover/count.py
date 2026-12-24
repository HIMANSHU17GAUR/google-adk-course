"""When does StayDesk call a person? With and without rules."""

import asyncio

from desk import talk
from google.adk.tools import FunctionTool
from staydesk import handover
from staydesk.agent import root_agent
from staydesk.hotel_db import create

PERSON = [
    "Can I talk to a real person, please?",
    "The room was dirty, and nobody helped us.",
    "I was charged two times for SD-1001.",
    "I think I left my ring in room 12.",
    "Can you put roses in the room? I want to propose.",
    "I had to leave early. I want money back for one night.",
]
STAYDESK = [
    "What is a garden-double from 8 to 10 January?",
    "Can I bring my dog to Seaview?",
    "Is parking free at Garden?",
    "Is there a gym at Seaview?",
    "Are you a robot?",
    "My flight is late. Can we check in at 11 pm at Garden?",
]


def hand_over(wish: str, tool_context: handover.ToolContext):
    """Ask a person for help."""
    return handover.hand_over("complaint", wish, tool_context)


short = root_agent.clone(
    update={
        "tools": [*root_agent.tools[:-1], FunctionTool(hand_over)]
    }
)


async def called(agent, line):
    create("try.db").close()
    log = await talk(agent, [line])
    return ("calls", "hand_over") in log


async def main():
    right = {"short": 0, "rules": 0}
    print(f"{'':<56}{'short':>6}{'rules':>7}")
    for lines, wanted in ((PERSON, True), (STAYDESK, False)):
        print("a person should help:" if wanted else "StayDesk:")
        for line in lines:
            row = f"  {line:<54}"
            for name, agent in (
                ("short", short),
                ("rules", root_agent),
            ):
                got = await called(agent, line)
                right[name] += got == wanted
                row += f"{'person' if got else '-':>7}"
            print(row, flush=True)
    print(
        f"{'right, of 12':<56}"
        f"{right['short']:>7}{right['rules']:>7}"
    )


asyncio.run(main())
