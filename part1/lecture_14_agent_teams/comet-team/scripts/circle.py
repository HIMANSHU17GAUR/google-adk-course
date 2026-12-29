"""Two departments, and nobody wants the question. How often does it go around?"""

import asyncio

from google.adk.agents import Agent

from agents.comet.team import SMALL
from scripts.helper import Talk

HOME = "You work for Comet, an internet company. "


def desk(rent: str, repair: str, **settings) -> Agent:
    """A front desk, a department for rented things and one for broken things."""
    return Agent(name="front_desk", model=SMALL, instruction=HOME + "You are the front desk. Send each question to a department.", sub_agents=[
        Agent(name="rental", model=SMALL, description=rent, instruction=HOME + f"Your department: {rent} Never answer anything else, send it to the right department.", **settings),
        Agent(name="repair", model=SMALL, description=repair, instruction=HOME + f"Your department: {repair} Never answer anything else, send it to the right department.", **settings)])


QUESTION = "The rented router is broken. Who pays for a new one?"
VAGUE = ("Rented routers. Not for broken things.", "Broken things. Not for rented things.")
CLEAR = ("Rented routers, also when they are broken. A new one is free.", "Broken things that belong to the customer.")


async def main():
    for name, team in (("vague descriptions", desk(*VAGUE)),
                       ("vague, but no way sideways or back", desk(*VAGUE, disallow_transfer_to_peers=True, disallow_transfer_to_parent=True)),
                       ("clear descriptions", desk(*CLEAR))):
        for _ in range(3):
            try:
                result = await Talk(team).say(QUESTION)
                way, text = [step.split("-> ")[1] for step in result.path], result.text
            except Exception as error:
                way, text = [], f"{type(error).__name__}: {error}"
            print(f"{name:<36} {len(way)} hand overs, {sum(result.tokens):>6,} tokens   {' '.join(text.split())[:44]}")


if __name__ == "__main__":
    asyncio.run(main())
