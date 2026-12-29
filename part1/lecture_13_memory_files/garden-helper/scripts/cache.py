"""The same long text at the beginning of each request. What stops Gemini from taking it out of the cache?"""

import asyncio
from datetime import datetime

from google.adk.agents import Agent

from scripts.helper import Shop
from scripts.price_list import LIST

BOOK = "The price list of Green Corner:\n" + "\n".join(f"{a['number']} {a['plant']} {a['pot_cm']} cm {a['price']} euros" for a in LIST[:500])
QUESTIONS = ["What does GC-0007 cost?", "And GC-0100?", "And GC-0250?", "And GC-0333?", "And GC-0400?", "And GC-0499?"]


def clock_first(context) -> str:
    return f"It is {datetime.now():%H:%M:%S}. Answer in one short sentence.\n{BOOK}"


def clock_last(context) -> str:
    return f"{BOOK}\nAnswer in one short sentence. It is {datetime.now():%H:%M:%S}."


async def main():
    for name, settings in (("the clock comes first", {"instruction": clock_first}),
                           ("the clock comes last", {"instruction": clock_last}),
                           ("static_instruction", {"static_instruction": BOOK + "\nAnswer in one short sentence.",
                                                   "instruction": lambda context: f"It is {datetime.now():%H:%M:%S}."})):
        shop, read, cached = Shop(Agent(name="prices", model="gemini-3.8-flash", **settings)), 0, []
        for question in QUESTIONS:
            result = await shop.say("nora", "prices", question)
            read, cached = read + sum(result.tokens), [*cached, result.cached]
        print(f"{name:<22} {read:,} tokens read, {sum(cached):,} of them from the cache = {sum(cached) / read:.0%}   {cached}")


if __name__ == "__main__":
    asyncio.run(main())
