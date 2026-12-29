"""Ten letters from the audience, tomorrow maybe a hundred. Each one is read alone. Then code counts, and one agent writes."""

import asyncio
import time
from collections import Counter
from typing import Literal

from google.adk import Agent, Context, Event, Workflow
from google.adk.workflow import node
from pydantic import BaseModel

from scripts.helper import Desk, nice

LETTERS = [
    "What a wonderful evening! My daughter still sings the songs.",
    "The actors were great, but row 9 is so narrow. My knees hurt.",
    "Popcorn for six euros? No thanks.",
    "I've loved every minute of it.",
    "We couldn't hear anything in the last row.",
    "On the stairs next to the bar, a step is loose. My mother nearly fell!",
    "Thank you to the friendly young man at the coat check.",
    "The second half was too long. And it was cold.",
    "Great light, great costumes, great cookies!",
    "Row 9 again. Has anybody ever sat there? It's much too narrow.",
]


class Opinion(BaseModel):
    mood: Literal["happy", "mixed", "unhappy"]
    topic: Literal["actors", "seats", "sound", "food", "staff", "building", "other"]
    danger: bool


read = Agent(
    name="read", model="gemini-3.5-flash-lite", output_schema=Opinion,
    instruction="This is a letter from our audience. What is the mood, and what is the main topic? If something isn't good, then this is the topic. "
                "Danger is true only if somebody could get hurt.")
write = Agent(
    name="write", model="gemini-3.5-flash-lite",
    instruction="You get numbers about the letters of our audience. Write two sentences for the director. Don't add anything.")


@node(rerun_on_resume=True)
async def letters(ctx: Context, node_input: list[str]):
    four = asyncio.Semaphore(4)

    async def one(number: int, letter: str) -> Opinion:
        async with four:                                                        # only four at the same time
            return Opinion.model_validate(await ctx.run_node(read, letter, run_id=f"letter-{number}", use_sub_branch=True))

    opinions = await asyncio.gather(*(one(number, letter) for number, letter in enumerate(node_input, 1)))
    for letter, opinion in zip(node_input, opinions):
        if opinion.danger:
            yield Event(message=f"DANGER, please look at this today: {letter}")
    moods, topics = Counter(o.mood for o in opinions), Counter(o.topic for o in opinions if o.mood != "happy")      # code counts
    yield Event(message=f"Counted: {dict(moods)}. What isn't good: {dict(topics)}")
    yield Event(message=await ctx.run_node(write, f"Letters: {len(opinions)}. Moods: {dict(moods)}. Problems: {dict(topics)}"))


def post(node_input) -> list[str]:
    return LETTERS


async def main():
    start = time.perf_counter()
    result = await Desk(Workflow(name="audience", edges=[("START", post, letters)])).send("go")
    for name, output, _ in result.steps:
        if name == "letters" and output:
            print(nice(output), "\n")
    print(f"{len(LETTERS)} letters, {result.requests} requests, {result.tokens} tokens, {time.perf_counter() - start:.1f} seconds")


asyncio.run(main())
