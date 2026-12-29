"""One agent for everything, or a team? The same twenty messages."""

import asyncio
import time

from agents.comet import tools
from agents.comet.alone import alone
from agents.comet.team import front_desk
from scripts.helper import Talk
from scripts.messages import MESSAGES

DESKS = {"billing": tools.BILLING, "technical": tools.TECHNICAL, "contracts": tools.CONTRACTS, "login": tools.LOGIN}


async def one(agent, message: str, desk: str):
    start = time.perf_counter()
    result = await Talk(agent).say(message)
    used = {step.split(": ")[1] for step in result.path if ": " in step}
    wrong = used - {tool.__name__ for tool in DESKS[desk]}
    return bool(wrong), sum(result.tokens), len(result.tokens), time.perf_counter() - start


async def main():
    for name, agent in (("one agent", alone), ("a team", front_desk)):
        runs = []
        for message, desk in MESSAGES:
            runs.append(await one(agent, message, desk))
        wrong, tokens, calls, seconds = (sum(column) for column in zip(*runs))
        print(f"{name:<10} {wrong} of 20 used a tool of the wrong desk   {tokens:,} tokens   {calls} requests   {seconds / 20:.1f} seconds for one answer")


if __name__ == "__main__":
    asyncio.run(main())
