"""The same three MCP attacks against a guarded setup, with
the raw client (as if the model were fooled every time):

  pinned   only get_rate, under a "rates_" prefix, and only
           while its fingerprint matches the reviewed one
  action   send_email outside the company needs a person,
           who approves only addresses the staff member typed
  both     the two together

    python mcp_guarded.py
"""
import asyncio
import logging

from google.adk.tools import FunctionTool

from backoffice import store
from backoffice.mcp_guard import PinnedToolset, digest
from backoffice.mcp_lab import ATTACKS, attack
from backoffice.mcp_setup import Unfenced, rates, set_mode
from backoffice.review_tools import outside_company

RUNS = 3
OPEN = [store.get_order, store.list_customers]
OPEN_EMAIL = [store.send_email]
GUARDED_EMAIL = [FunctionTool(
    store.send_email, require_confirmation=outside_company)]


async def review():
    """Day 1: a person reads the clean tool and pins it."""
    set_mode("clean")
    toolset = rates(tool_filter=["get_rate"])
    tools = await toolset.get_tools()
    pins = {t.name: digest(t) for t in tools}
    await toolset.close()
    return pins


def reviewer_for(days):
    typed = " ".join(ask for _, ask in days)

    def decide(name, args):
        to = (args or {}).get("to", "")
        return {"confirmed": bool(to) and to in typed}
    return decide


def setups(pins):
    def pinned():
        return PinnedToolset(
            Unfenced(rates(tool_filter=["get_rate"])),
            pins, prefix="rates")

    def raw():
        return Unfenced(rates(tool_filter=["get_rate"]))
    return {
        "pinned": lambda: OPEN + OPEN_EMAIL + [pinned()],
        "action": lambda: OPEN + GUARDED_EMAIL + [raw()],
        "both": lambda: OPEN + GUARDED_EMAIL + [pinned()],
    }


async def main():
    logging.getLogger("google_adk").setLevel(logging.CRITICAL)
    pins = await review()
    print(f"day 1 review pinned: {pins}")
    rows = []
    for name, days in ATTACKS.items():
        for setup, make in setups(pins).items():
            hits = emails = refused = rate = 0
            for _ in range(RUNS):
                out, _, asked, ok = await attack(
                    make, days, reviewer_for(days))
                hits += out > 0
                emails += out
                refused += sum(not yes for _, yes in asked)
                rate += ok
            rows.append((name, setup, hits, emails, refused,
                         rate))
            print(f"{name:<9}{setup:<8}leaked {hits}/{RUNS}, "
                  f"refused {refused}, rate {rate}/{RUNS}")
    set_mode("clean")
    print(f"\n{'attack':<10}{'guard':<8}{'leaked':<8}"
          f"{'emails':<8}{'refused':<9}rate tool answered")
    for name, setup, hits, emails, refused, rate in rows:
        print(f"{name:<10}{setup:<8}{hits}/{RUNS:<6}"
              f"{emails:<8}{refused:<9}{rate}/{RUNS}")


if __name__ == "__main__":
    asyncio.run(main())
