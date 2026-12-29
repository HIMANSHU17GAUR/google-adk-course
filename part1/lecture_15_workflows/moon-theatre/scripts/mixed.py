"""Three invoices at the same time. Who gets the money? No model here."""

import asyncio

from google.adk import Event, Workflow
from google.adk.workflow import node

from scripts.helper import Desk

INVOICES = [{"to": "Brightbox", "euros": 438}, {"to": "Stitch and Co", "euros": 84}, {"to": "Popcorn Planet", "euros": 279}]


def pile(node_input): return INVOICES
def write_state(node_input): return Event(state={"invoice": node_input}, output=node_input)
async def check(node_input):
    await asyncio.sleep(0.5)
    return node_input
def pay_from_state(invoice: dict): return f"{invoice['euros']} euros to {invoice['to']}"
def pay_from_input(node_input: dict): return f"{node_input['euros']} euros to {node_input['to']}"


async def main():
    for title, pay in (("The step takes the invoice from the state", pay_from_state), ("The step gets it from the step before", pay_from_input)):
        one = Workflow(name="one", edges=[("START", write_state, check, pay)])
        result = await Desk(Workflow(name="many", edges=[("START", pile, node(one, parallel_worker=True))])).send("go")
        print(f"\n{title}:")
        for line in result.steps[-1][1]:
            print("  ", line)


asyncio.run(main())
