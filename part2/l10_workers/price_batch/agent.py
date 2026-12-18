"""One bad item: fail the batch, or carry on?"""
import asyncio

from google.adk import Event, Workflow
from google.adk.workflow import node

PRICES = {"pen": 10, "notebook": 60, "bag": 450}


def split(node_input: str) -> list[str]:
    return [w.strip() for w in node_input.split(",")]


@node(parallel_worker=True, max_parallel_workers=2)
async def strict_price(node_input: str):
    await asyncio.sleep(0.5)          # a slow price API
    price = PRICES[node_input]        # KeyError if unknown
    return {"item": node_input, "price": price}


@node(parallel_worker=True, max_parallel_workers=2)
async def safe_price(node_input: str):
    await asyncio.sleep(0.5)
    if node_input not in PRICES:      # report, don't crash
        return {"item": node_input, "error": "unknown"}
    return {"item": node_input,
            "price": PRICES[node_input]}


def report(node_input: list[dict]):
    ok = [r for r in node_input if "price" in r]
    bad = [r["item"] for r in node_input if "error" in r]
    total = sum(r["price"] for r in ok)
    return Event(message=f"Priced {len(ok)}: Rs {total}. "
                         f"For a person: {bad or 'none'}")


strict = Workflow(
    name="strict",
    edges=[("START", split, strict_price, report)])

root_agent = Workflow(
    name="price_batch",
    edges=[("START", split, safe_price, report)])
