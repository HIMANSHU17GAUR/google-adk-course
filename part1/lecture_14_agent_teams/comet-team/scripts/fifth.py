"""A fifth specialist: television. Does its new sign take customers away from the others?"""

import asyncio

from google.adk.agents import Agent

from agents.comet.team import SMALL, STYLE, front_desk
from scripts.messages import MESSAGES
from scripts.routing import first_desk

FIRST_TRY = "Everything about television: a bad picture, channels, films, prices of the TV packages."
SECOND_TRY = "Television: channels, the TV box, the remote control, a black picture. Not for slow internet, and not for prices or bills."
THIRD_TRY = SECOND_TRY + " Not for Netflix or other films from the internet that stop: that's the line, so it's for technical."
ABOUT_TV = [("The picture on my television is black", "tv"), ("The remote control does nothing", "tv"), ("I can't find the sports channel", "tv")]


def team(sign: str) -> Agent:
    tv = Agent(name="tv", model=SMALL, description=sign, instruction="You help with television at Comet, an internet company." + STYLE)
    return front_desk.clone(update={"sub_agents": [agent.clone() for agent in front_desk.sub_agents] + [tv]})


async def main():
    questions = MESSAGES + ABOUT_TV
    for title, sign in (("first try", FIRST_TRY), ("second try", SECOND_TRY), ("third try", THIRD_TRY)):
        desks = await asyncio.gather(*(first_desk(team(sign), message) for message, _ in questions for _ in range(3)))
        pairs = [(*questions[n // 3], desk) for n, desk in enumerate(desks)]
        old, new = [p for p in pairs if p[1] != "tv"], [p for p in pairs if p[1] == "tv"]
        print(f"\n{title}: {sum(p[1] == p[2] for p in old)} of {len(old)} old messages right, {sum(p[1] == p[2] for p in new)} of {len(new)} about television")
        for message, right, desk in sorted({p for p in pairs if p[1] != p[2]}):
            print(f"   {pairs.count((message, right, desk))} of 3  {message[:50]:<52} {right} -> {desk}")


if __name__ == "__main__":
    asyncio.run(main())
