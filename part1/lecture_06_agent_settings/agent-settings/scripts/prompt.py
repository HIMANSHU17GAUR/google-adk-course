"""Tries an instruction from a file, several times: uv run python -m scripts.prompt 1_weak 05"""

import asyncio
import sys
from pathlib import Path

from google.adk.agents import Agent

from scripts.helper import MODEL, ask

instruction = Path(f"prompts/{sys.argv[1]}.md").read_text()
invoice = next(Path("data/invoices").glob(f"{sys.argv[2]}*")).read_text()
times = int(sys.argv[3]) if len(sys.argv) > 3 else 1

agent = Agent(name="invoice_agent", model=MODEL, instruction=instruction)


async def main():
    answers = await asyncio.gather(*[ask(agent, invoice) for _ in range(times)])
    for number, (answer, _) in enumerate(answers, 1):
        print(f"--- answer {number}, {len(answer)} characters")
        print(answer.strip())


asyncio.run(main())
