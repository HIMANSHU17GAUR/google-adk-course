"""The morning job: read all documents, check them with code, and sort them."""

import asyncio
import csv
from pathlib import Path

from pydantic import ValidationError

from agents.invoice_agent.agent import root_agent
from agents.invoice_agent.schema import Invoice
from scripts.helper import ask

gate = asyncio.Semaphore(4)


def problems(form: Invoice) -> list[str]:
    """Things that code can check better than a model."""
    found = []
    if form.lines and abs(sum(line.amount for line in form.lines) - form.net) > 0.01:
        found.append("the lines do not fit the net amount")
    if abs(form.net + form.vat - form.total) > 0.01:
        found.append("net and VAT do not fit the total")
    if form.document != "invoice":
        found.append(f"this is no invoice: {form.document}")
    for name in ("number", "order", "issued", "due"):
        if getattr(form, name) is None:
            found.append(f"missing: {name}")
    if form.issued and form.due and (form.due - form.issued).days < 7:
        found.append("very short time to pay")
    if form.needs_human:
        found.append(f"agent: {form.reason}")
    return found


async def read(file: Path) -> tuple[Path, Invoice | None, list[str]]:
    async with gate:
        for attempt in (1, 2):  # one more try, then a person
            try:
                answer, _ = await ask(root_agent, file.read_text())
                form = Invoice.model_validate_json(answer)
                return file, form, problems(form)
            except ValidationError as error:
                print(file.name, "attempt", attempt, "does not fit:", error.error_count())
    return file, None, ["no valid form after two attempts"]


async def main():
    files = sorted(Path("data/invoices").glob("*.txt"))
    rows = await asyncio.gather(*[read(file) for file in files])
    with open("result.csv", "w", newline="") as out:
        table = csv.writer(out)
        table.writerow(["file", "supplier", "number", "total", "currency", "due", "check"])
        for file, form, found in rows:
            data = form.model_dump() if form else {}
            fields = [data.get(k) for k in ("supplier", "number", "total", "currency", "due")]
            table.writerow([file.name, *fields, "; ".join(found)])
            mark = "PERSON" if found else "pay   "
            total = f"{data.get('total', 0):9.2f} {data.get('currency', '')}"
            print(mark, f"{file.stem:15}", total, "|", found[0] if found else "")
    print(sum(not found for *_, found in rows), "can be paid,",
          sum(bool(found) for *_, found in rows), "need a person")


asyncio.run(main())
