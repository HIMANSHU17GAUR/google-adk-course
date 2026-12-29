"""Twenty real messages. Does each one land at the right desk? Bad descriptions against good ones."""

import asyncio

from agents.comet.team import front_desk
from scripts.helper import Talk
from scripts.messages import MESSAGES

NAMES_ONLY = {"billing": "Handles billing.", "technical": "Handles technical things.",
              "contracts": "Handles contracts.", "login": "Handles accounts."}


def team(descriptions: dict[str, str] | None = None):
    """The same team. Only the descriptions are different."""
    if not descriptions:
        return front_desk.clone()
    return front_desk.clone(update={"sub_agents": [a.clone(update={"description": descriptions[a.name]}) for a in front_desk.sub_agents]})


async def first_desk(agent, message: str) -> str:
    """Where does the first message land?"""
    path = (await Talk(agent).say(message)).path
    return next((step.split("-> ")[1] for step in path if "->" in step), "front_desk")


async def main():
    for title, descriptions in (("short descriptions", NAMES_ONLY), ("good descriptions", None)):
        desks = await asyncio.gather(*(first_desk(team(descriptions), message) for message, _ in MESSAGES for _ in range(3)))
        wrong = [(MESSAGES[n // 3][0], MESSAGES[n // 3][1], desk) for n, desk in enumerate(desks) if desk != MESSAGES[n // 3][1]]
        print(f"\n{title}: {len(desks) - len(wrong)} of {len(desks)} right")
        for message, right, desk in sorted(set(wrong)):
            print(f"   {wrong.count((message, right, desk))} of 3  {message:<52} {right} -> {desk}")


if __name__ == "__main__":
    asyncio.run(main())
