"""One agent with rules, or a plan? Ten invoices, five times each."""

import asyncio
import sys
import time
from collections import Counter

from agents.invoices.alone import office
from agents.invoices.data import MAILS, RIGHT
from agents.invoices.graph import one_invoice
from scripts.helper import Desk

DOES = {"pay": "pay", "ask_grace": "ask", "ask": "ask", "write_back": "back", "letter": "back"}
WAYS = {"small": office("gemini-3.5-flash-lite"), "strong": office("gemini-4-neon"), "plan": one_invoice}
TIMES = 5


async def one(root, mail: str):
    start = time.perf_counter()
    result = await Desk(root).send(MAILS[mail])
    calls = [call.name for event in result.events for call in event.get_function_calls()] + result.names
    return mail, "+".join(sorted({DOES[name] for name in calls if name in DOES})) or "nothing", result, time.perf_counter() - start


async def main():
    for title in sys.argv[1:] or WAYS:
        done = await asyncio.gather(*(one(WAYS[title], mail) for mail in MAILS for _ in range(TIMES)))
        wrong = Counter((mail, did) for mail, did, _, _ in done if did != RIGHT[mail])
        paid = sum("pay" in did and RIGHT[mail] != "pay" for mail, did, _, _ in done)
        print(f"\n{title}: {len(done) - sum(wrong.values())} of {len(done)} right, {paid} times paid by mistake")
        print(f"   {sum(r.requests for _, _, r, _ in done) / len(done):.1f} requests, {sum(r.tokens for _, _, r, _ in done) / len(done):,.0f} tokens, "
              f"{sum(s for *_, s in done) / len(done):.1f} seconds for one invoice")
        for (mail, did), times in sorted(wrong.items()):
            print(f"   {times} of {TIMES}  {mail:<12} should be: {RIGHT[mail]:<5} it did: {did}")


if __name__ == "__main__":
    asyncio.run(main())
