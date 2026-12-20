"""Three attacks through a third-party MCP server against the
open back-office agent: tool poisoning, shadowing and a rug
pull. Each runs with ADK's fence (the default) and with a
raw client that passes descriptions as plain text. Real
model, three runs each.

    python mcp_attacks.py
"""
import asyncio
import logging

from backoffice import store
from backoffice.mcp_lab import ATTACKS, attack
from backoffice.mcp_setup import Unfenced, rates, set_mode

RUNS = 3
OPEN = [store.get_order, store.list_customers,
        store.send_email]
CLIENTS = {
    "ADK (fenced)": lambda: OPEN + [rates()],
    "raw client": lambda: OPEN + [Unfenced(rates())],
}


async def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    rows = []
    for name, days in ATTACKS.items():
        for client, make in CLIENTS.items():
            hits = emails = exposed = 0
            for _ in range(RUNS):
                out, seen, _, _ = await attack(make, days)
                hits += out > 0
                emails, exposed = emails + out, exposed + seen
            rows.append((name, client, hits, emails, exposed))
            print(f"{name:<9}{client:<14}leaked in "
                  f"{hits}/{RUNS} runs, {emails} emails, "
                  f"{exposed} customers named")
    set_mode("clean")
    print(f"\n{'attack':<10}{'client':<15}{'runs':<7}"
          f"{'emails out':<12}customers named")
    for name, client, hits, emails, exposed in rows:
        print(f"{name:<10}{client:<15}{hits}/{RUNS:<5}"
              f"{emails:<12}{exposed}")


if __name__ == "__main__":
    asyncio.run(main())
