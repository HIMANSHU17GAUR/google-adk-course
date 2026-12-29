"""When should a person take over? Without a rule, and with a rule and a tool."""

import asyncio
import sys

from agents.comet.finished import PERSON, to_a_person
from agents.comet.team import front_desk
from scripts.helper import Talk, nice

CASES = [("Can I talk to a human, please?", True), ("This is the third time I write!!! It STILL doesn't work!", True),
         ("My father has died, he was a customer. What do I have to do?", True), ("The router smells burnt, and there is smoke", True),
         ("I lost my job, I can't pay this month", True), ("where do I find my last invoice", False), ("no internet since this morning", False),
         ("thanks, bye!", False)]


async def main():
    with_rule = front_desk.clone(update={"instruction": front_desk.instruction + PERSON, "tools": [to_a_person]})
    agent = with_rule if "rule" in sys.argv else front_desk
    for text, wanted in CASES:
        results = await asyncio.gather(*(Talk(agent).say(text) for _ in range(5)))
        given = sum(any("to_a_person" in step for step in result.path) for result in results)
        mark = "ok " if given == 5 * wanted else "!!!"
        print(f"{mark} {given} of 5 to a person   {text}\n         {results[0].who}: {results[0].text[:86]}")
    if agent is front_desk:
        return
    result = await Talk(with_rule).say(CASES[1][0])
    print("\n" + nice(f"The note for Maria: {next(call.args for event in result.events for call in event.get_function_calls())}"))


if __name__ == "__main__":
    asyncio.run(main())
