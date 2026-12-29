"""Lena changes the topic. Who gets her second message, and how does it travel?"""

import asyncio

from agents.comet.team import front_desk
from scripts.helper import Talk

FIRST, SECOND = "My wifi is so slow in the evening.", "Thanks! And what does the bigger plan cost?"


def team(**settings):
    return front_desk.clone(update={"sub_agents": [a.clone(update=settings) for a in front_desk.sub_agents]})


async def main():
    print(f"{'setting':<27} {'gets it':<10} {'hand overs':<50} answers")
    for name, settings in (("normal", {}),
                           ("disallow_transfer_to_peers", {"disallow_transfer_to_peers": True}),
                           ("disallow_transfer_to_parent", {"disallow_transfer_to_parent": True}),
                           ("both", {"disallow_transfer_to_peers": True, "disallow_transfer_to_parent": True})):
        talk = Talk(team(**settings))
        await talk.say(FIRST)
        result = await talk.say(SECOND)
        starts = result.events[0].author
        steps = [step for step in result.path if "->" in step]
        print(f"{name:<27} {starts:<10} {', '.join(steps) or '-':<50} {result.who}")


if __name__ == "__main__":
    asyncio.run(main())
