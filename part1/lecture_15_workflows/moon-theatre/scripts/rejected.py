"""The short way to a yes: require_confirmation. But look at the step after a no."""

import asyncio

from google.adk import Event, Workflow
from google.adk.workflow import node

from scripts.helper import Desk


@node(require_confirmation=True)
def pay(node_input): return "960 euros are paid."


def thank_you(node_input): return Event(message=f"Dear Stitch and Co, we have paid. ({node_input})")


def careful(node_input):
    return Event(message=f"Not paid: {node_input['error']}" if isinstance(node_input, dict) else "Dear Stitch and Co, we have paid.")


async def main():
    for title, step in (("without a look", thank_you), ("with a look", careful)):
        desk = Desk(Workflow(name="pay_it", edges=[("START", pay, step)]))
        question = (await desk.send("go")).question
        print(f"{title:<16} Grace says no. Then: {(await desk.reply(question, {'confirmed': False})).text}")


asyncio.run(main())
