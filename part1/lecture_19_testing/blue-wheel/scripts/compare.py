"""Two instructions, or two models? The same questions for all of them, and then a table.

python -m scripts.compare fifty 1:gemini-3.5-flash-lite 2:gemini-3.5-flash-lite
"""

import asyncio
import json
import sys
from pathlib import Path
from statistics import median

from agents.bike_desk.agent import root_agent
from scripts.ask import Answer, ask
from scripts.judge import judge
from scripts.make_set import read_table
from scripts.metrics import invented_numbers, right_tools
from google.genai.types import FunctionCall

HERE = Path(__file__).parents[1]
# Dollars for one million tokens, in and out (28 December 2026)
PRICES = {"gemini-3.5-flash-lite": (0.30, 2.50), "gemini-3.8-flash": (1.50, 7.50)}
some = asyncio.Semaphore(8)  # not all at the same time


def all_facts(question: str, answer, agent) -> str:
    """Everything that the agent could know: rules, tools, the question, the results."""
    tools = [f"{tool.__name__}: {tool.__doc__}" for tool in agent.tools]
    return "\n".join([agent.instruction, *tools, question, *map(str, answer.results)])


async def one(row, agent) -> dict:
    id, question, calls, good = row
    async with some:
        try:
            answer = await ask(question, agent=agent)
        except Exception as error:  # a crash is a wrong answer, too
            return {"id": id, "right": False, "tools": False, "numbers": False, "words": False,
                    "why": f"crash: {error!r}", **vars(Answer())}
        tools = right_tools(calls, [FunctionCall(name=n, args=v) for n, v in answer.calls])
        facts = all_facts(question, answer, agent)
        invented = invented_numbers(answer.text, facts + good)
        words, why = await judge(question, good, answer.text, facts)
    marks = {"tools": tools, "numbers": not invented, "words": words}
    return {"id": id, "right": all(marks.values()), **marks, "why": why, **vars(answer)}


async def main(table: str, versions: list[str], times: int = 1):
    rows = read_table(table)
    print(f"{'version':<28}{'right':>8}{'tools':>7}{'numbers':>9}{'words':>7}{'seconds':>9}{'tokens':>8}{'$ per 1000':>12}")
    for version in versions:
        number, model = version.split(":")
        text = (HERE / f"versions/{number}.txt").read_text()
        agent = root_agent.model_copy(update={"instruction": text, "model": model})
        done = await asyncio.gather(*[one(row, agent) for row in rows * times])
        cost = [d["tokens_in"] * PRICES[model][0] + d["tokens_out"] * PRICES[model][1] for d in done]
        print(
            f"{version:<28}{sum(d['right'] for d in done):>4}/{len(done):<3}"
            f"{sum(d['tools'] for d in done):>7}{sum(d['numbers'] for d in done):>9}"
            f"{sum(d['words'] for d in done):>7}"
            f"{median(d['seconds'] for d in done):>9.1f}"
            f"{sum(d['tokens_in'] + d['tokens_out'] for d in done) // len(done):>8}"
            f"{sum(cost) / len(done) / 1000:>12.2f}"
        )
        (HERE / f"reports/{table}_{number}_{model}.json").write_text(
            json.dumps(done, indent=2, ensure_ascii=False)
        )


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2:]))
