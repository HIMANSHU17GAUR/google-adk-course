"""What does a hand over cost? The same three questions, one agent and a team."""

import asyncio
import logging

from agents.comet.alone import alone
from agents.comet.team import front_desk
from scripts.helper import Talk

QUESTIONS = ["I paid twice in December!", "And my internet is slow in the evening.", "How much is the plan with 1000 Mbit?"]


async def main():
    logging.disable(logging.NOTSET)          # here, we want to see what ADK says
    logging.getLogger("google_adk").setLevel(logging.WARNING)
    for name, agent in (("one agent with all tools", alone), ("the team", front_desk)):
        talk, total, requests = Talk(agent), 0, 0
        print(f"\n{name}")
        for question in QUESTIONS:
            result = await talk.say(question)
            total, requests = total + sum(result.tokens), requests + len(result.tokens)
            print(f"   {question}\n      {result.tokens}  {', '.join(result.path)}")
        print(f"   {requests} requests, {total:,} tokens")


if __name__ == "__main__":
    asyncio.run(main())
