"""Is the new instruction really better? Count it: uv run python -m scripts.score"""

import asyncio
from pathlib import Path

from agents.invoice_agent.agent import root_agent
from agents.invoice_agent.schema import Invoice
from scripts.helper import ask

# What a person found out: the last day to pay, and does a person have to look at it?
TRUTH = {
    "01": ("2027-01-01", False), "02": ("2026-12-14", True), "03": ("2027-01-03", False),
    "06": (None, True), "07": (None, True), "10": (None, True), "11": (None, True),
}
OLD = "Read the invoice, and fill in the form."
NEW = root_agent.instruction
gate = asyncio.Semaphore(4)


async def check(agent, number: str) -> list[str]:
    """Returns the mistakes for one document."""
    due, person = TRUTH[number]
    async with gate:
        text = next(Path("data/invoices").glob(f"{number}*")).read_text()
        form = Invoice.model_validate_json((await ask(agent, text))[0])
    wrong = [f"{number}: person {form.needs_human}"] if form.needs_human != person else []
    if due and str(form.due) != due:
        wrong.append(f"{number}: due {form.due}")
    return wrong


async def main():
    for name, text in {"old": OLD, "new": NEW}.items():
        agent = root_agent.clone(update={"instruction": text})
        results = await asyncio.gather(*[check(agent, n) for n in TRUTH for _ in range(2)])
        good = sum(not wrong for wrong in results)
        print(f"{name}: {good} of {len(results)} are right")
        print("   ", sorted({text for wrong in results for text in wrong}) or "no mistakes")


asyncio.run(main())
