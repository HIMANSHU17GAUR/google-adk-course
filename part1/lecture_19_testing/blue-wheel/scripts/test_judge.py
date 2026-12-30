"""Who checks the judge? Twelve real answers, and Mara has marked them herself."""

import asyncio
import json
from pathlib import Path

from agents.bike_desk.agent import root_agent
from scripts.judge import BETTER, FIRST, judge

MARKED = json.loads((Path(__file__).parents[1] / "evals/marked.json").read_text())
TOOLS = "\n".join(f"{tool.__name__}: {tool.__doc__}" for tool in root_agent.tools)


async def main():
    for name, text in (("first", FIRST), ("better", BETTER)):
        marks = await asyncio.gather(
            *[
                judge(m["question"], m["good"], m["answer"], text=text,
                      facts=f"{root_agent.instruction}\n{TOOLS}\n{m['results']}")
                for m in MARKED
            ]
        )
        same = [mark == m["right"] for m, (mark, _) in zip(MARKED, marks)]
        print(f"\n{name} judge: {sum(same)} of {len(same)} like Mara")
        for m, (mark, why), ok in zip(MARKED, marks, same):
            if not ok:
                print(f"  {'right' if mark else 'wrong'}?  {m['answer'][:88]}\n          {why[:150]}")


if __name__ == "__main__":
    asyncio.run(main())
